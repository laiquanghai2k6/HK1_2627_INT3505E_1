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



## Kiểm tra bằng curl

Tạo JWT để kiểm thử ngay trên máy, dùng cùng secret ở trên:

```powershell
$env:TOKEN = python -c "import jwt,os,time; print(jwt.encode({'sub':'hai','exp':int(time.time())+3600},os.environ['JWT_SECRET'],algorithm='HS256'))"
'{"name":"book"}' | curl.exe -i -X POST http://127.0.0.1:5000/items -H 'Content-Type: application/json' --data-binary '@-'
'{"name":"book"}' | curl.exe -i -X POST http://127.0.0.1:5000/items -H 'Authorization: Bearer bad' -H 'Content-Type: application/json' --data-binary '@-'
'{"name":""}' | curl.exe -i -X POST http://127.0.0.1:5000/items -H "Authorization: Bearer $env:TOKEN" -H 'Content-Type: application/json' --data-binary '@-'
'{"name":"book"}' | curl.exe -i -X POST http://127.0.0.1:5000/items -H "Authorization: Bearer $env:TOKEN" -H 'Content-Type: application/json' --data-binary '@-'
curl.exe -i http://127.0.0.1:5000/items/1 -H "Authorization: Bearer $env:TOKEN"
'{"name":"new book"}' | curl.exe -i -X PATCH http://127.0.0.1:5000/items/1 -H "Authorization: Bearer $env:TOKEN" -H 'Content-Type: application/json' --data-binary '@-'
curl.exe -i -X DELETE http://127.0.0.1:5000/items/1 -H "Authorization: Bearer $env:TOKEN"
```
![token không hợp lệ](../image/4.png)
![token hợp lệ](../image/5.png)


```powershell
1..11 | ForEach-Object { '{"name":"demo"}' | curl.exe -s -o NUL -w '%{http_code} ' -X POST http://127.0.0.1:5000/items -H "Authorization: Bearer $env:TOKEN" -H 'Content-Type: application/json' --data-binary '@-' }
```


