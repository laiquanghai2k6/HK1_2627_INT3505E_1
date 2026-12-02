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

![Khởi động docker](../image/1.png)
![Test url](../image/2.png)


## Kiểm tra CI/CD trên GitHub

![Lỗi do chưa có vps](../image/3.png)
