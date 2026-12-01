# Bài 2 - Bốn lớp bảo vệ Flask API

## Yêu cầu và cách làm


## Cài đặt và chạy tại localhost

PowerShell tại thư mục bài này:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:JWT_SECRET = 'replace-with-a-random-secret-at-least-32-characters'
$env:DATABASE_URL = 'sqlite:///items.db'
$env:LIMITER_STORAGE_URI = 'memory://'
$env:HTTPS_ONLY = '0'
python app_secure.py
```

`HTTPS_ONLY=0` chỉ dành cho curl HTTP cục bộ. Khi triển khai thật, bật `HTTPS_ONLY=1`, đặt reverse proxy TLS và cấu hình proxy đáng tin cậy; không gửi JWT qua HTTP public. `memory://` chỉ phù hợp một process local. Nhiều instance dùng Redis (`redis://<host>:6379/0`) làm storage chung. Đổi `JWT_SECRET` thành secret ngẫu nhiên riêng, tuyệt đối không dùng chuỗi mẫu trong production. File `.env.example` chỉ là mẫu và chương trình không tự nạp `.env`.

## Kiểm tra bằng curl

Tạo JWT để kiểm thử ngay trên máy, dùng cùng secret ở trên:

```powershell
$env:TOKEN = python -c "import jwt,os,time; print(jwt.encode({'sub':'hai','exp':int(time.time())+3600},os.environ['JWT_SECRET'],algorithm='HS256'))"
curl.exe -i -X POST http://127.0.0.1:5000/items -H 'Content-Type: application/json' --data-raw '{"name":"book"}'
curl.exe -i -X POST http://127.0.0.1:5000/items -H 'Authorization: Bearer bad' -H 'Content-Type: application/json' --data-raw '{"name":"book"}'
curl.exe -i -X POST http://127.0.0.1:5000/items -H "Authorization: Bearer $env:TOKEN" -H 'Content-Type: application/json' --data-raw '{"name":""}'
curl.exe -i -X POST http://127.0.0.1:5000/items -H "Authorization: Bearer $env:TOKEN" -H 'Content-Type: application/json' --data-raw '{"name":"book"}'
curl.exe -i http://127.0.0.1:5000/items/1 -H "Authorization: Bearer $env:TOKEN"
curl.exe -i -X PATCH http://127.0.0.1:5000/items/1 -H "Authorization: Bearer $env:TOKEN" -H 'Content-Type: application/json' --data-raw '{"name":"new book"}'
curl.exe -i -X DELETE http://127.0.0.1:5000/items/1 -H "Authorization: Bearer $env:TOKEN"
```

Kỳ vọng lần lượt: `401` thiếu/sai token; `400` name rỗng; `201` khi hợp lệ; các lệnh CRUD có quyền đúng trả `200/204`. Dùng vòng lặp với token hợp lệ để chứng minh `429`:

```powershell
1..11 | ForEach-Object { curl.exe -s -o NUL -w '%{http_code} ' -X POST http://127.0.0.1:5000/items -H "Authorization: Bearer $env:TOKEN" -H 'Content-Type: application/json' --data-raw '{"name":"demo"}' }
```

Nếu đã gọi POST nhiều lần trước đó, hạn mức 10/phút sẽ hết sớm hơn. Response thành công có `X-Content-Type-Options: nosniff`, `Content-Security-Policy` và `Cache-Control: no-store`. HSTS chỉ có ý nghĩa khi dùng HTTPS.

Chạy tự kiểm tra: `pytest -q`. Các ca kiểm tra gồm token thiếu/sai/hết hạn, tên không hợp lệ, quyền trên từng item, headers và 429.

