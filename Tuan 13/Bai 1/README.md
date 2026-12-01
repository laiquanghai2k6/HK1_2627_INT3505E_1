# Bài 1 - Docker và GitHub Actions cho Flask API


## Chạy cục bộ

Trong PowerShell tại thư mục bài này:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -q
python -m flask --app app run
```

Terminal thứ hai:

```powershell
curl.exe -i http://127.0.0.1:5000/healthz
curl.exe -i http://127.0.0.1:5000/readyz
docker build -t soa-b10:local .
docker run --rm -p 8001:8000 soa-b10:local
curl.exe -i http://127.0.0.1:8000/healthz
```

![Khởi động docker](image/1.png)
![Test url](image/2.png)


## Kiểm tra CI/CD trên GitHub

1. Push repo lên GitHub. Workflow chạy khi push nhánh `main` có thay đổi trong bài 1 hoặc khi chạy `workflow_dispatch`.
2. Mở **Actions → Tuan 13 Bai 1 CI CD**; job `test` chạy `pytest`, job `publish` đẩy `ghcr.io/<owner>/<repo>:<40-character SHA>`. Kiểm tra **Packages** và tag đúng commit.
3. Nếu có VM Ubuntu và muốn chạy job `deploy`, tạo GitHub environment `production` (có thể yêu cầu reviewer) và các secrets `PROD_HOST`, `PROD_USER`, `SSH_KEY`. Trên VM cài Docker/curl, đặt script `deploy.sh` của bài này tại `/opt/api/deploy.sh`, `chmod +x`, đăng nhập GHCR bằng credential có `read:packages` nếu package private. Tạo thư mục `/opt/api` với quyền ghi của user SSH.
4. Chạy deploy thủ công trên VM nếu cần: `/opt/api/deploy.sh <SHA> <owner/repo>`. Script pull image, kiểm tra candidate ở cổng 18000, chuyển app sang cổng loopback 8000 và thử `/healthz`. Cấu hình TLS reverse proxy của VM trỏ đến `127.0.0.1:8000` trước khi public. Trên một VM, bước chuyển container có thể gián đoạn ngắn; nếu smoke test thất bại, script khôi phục image trước đó.

Nếu chưa có VM, job deploy sẽ chưa thể chạy. Để kiểm chứng riêng test/publish mà chưa cấu hình production, dùng fork/nhánh tạm điều chỉnh job deploy theo môi trường của mình; không coi đây là minh chứng deploy thành công.

