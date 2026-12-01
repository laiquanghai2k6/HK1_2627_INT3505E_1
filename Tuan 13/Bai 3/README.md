# Bài 3 - Prometheus, Grafana RED và cảnh báo




## Chạy và kiểm tra

Từ PowerShell ở thư mục này:

```powershell
Copy-Item .env.example .env
# Sửa GRAFANA_ADMIN_PASSWORD trong .env thành mật khẩu riêng.
docker compose up -d --build
docker compose ps
curl.exe -i http://127.0.0.1:9090/-/ready
curl.exe 'http://127.0.0.1:9090/api/v1/targets'
```

Truy cập [Prometheus Targets](http://127.0.0.1:9090/targets), job `flask-api` phải **UP**. Truy cập [Grafana](http://127.0.0.1:3000), đăng nhập `admin` bằng mật khẩu đã đặt rồi mở folder **SOA → SOA B10 - Flask RED**. Dashboard và datasource được provision tự động.

Phát sinh traffic bằng cách gửi request từ mạng Compose (không public cổng app):

```powershell
1..30 | ForEach-Object { docker compose exec -T app python -c "import urllib.request,json; req=urllib.request.Request('http://127.0.0.1:8000/orders',data=json.dumps({'account_id':'demo'}).encode(),headers={'Content-Type':'application/json'}); print(urllib.request.urlopen(req).status)" }
```

Kiểm tra metric trực tiếp trong container:

```powershell
docker compose exec -T app python -c "import urllib.request; t=urllib.request.urlopen('http://127.0.0.1:8000/metrics').read().decode(); print('\n'.join(x for x in t.splitlines() if x.startswith('flask_http_request_duration_seconds_count')))"
```

Mở [Prometheus Rules](http://127.0.0.1:9090/rules) để thấy `ApiHighErrorRate`. Để thử cảnh báo, gửi ít nhất 30 request với `account_id=fail` trong mỗi phút suốt hơn một phút; `DEMO_FAILURE=1` trong Compose chỉ dùng để tạo lỗi có kiểm soát:

```powershell
1..40 | ForEach-Object { docker compose exec -T app python -c "import urllib.request,json,urllib.error; req=urllib.request.Request('http://127.0.0.1:8000/orders',data=json.dumps({'account_id':'fail'}).encode(),headers={'Content-Type':'application/json'}); exec('try:\n print(urllib.request.urlopen(req).status)\nexcept urllib.error.HTTPError as e:\n print(e.code)')" }
```

Sau khoảng một phút, lặp lại vòng lặp và kiểm tra [Prometheus Alerts](http://127.0.0.1:9090/alerts). Rule sẽ ở `pending` rồi `firing` nếu số request trong cửa sổ đo còn đủ. Alert do Prometheus đánh giá; ví dụ không cấu hình nơi gửi thông báo.

## SLI, SLO và error budget

- SLI availability: số HTTP response không phải 5xx / tổng số HTTP response, chỉ tính request nghiệp vụ; không tính `/metrics` và health probe.
- SLO minh họa: 99,9% request nghiệp vụ không trả 5xx trong cửa sổ trượt 30 ngày, khi có tối thiểu 1000 request. Với 100.000 request đủ điều kiện, error budget là 100 request lỗi. Nếu đo availability theo thời gian liên tục 30 ngày thì 0,1% tương ứng tối đa 43,2 phút; đây là định nghĩa khác với SLI theo request.
- Chính sách: khi budget cạn, tạm dừng rollout và ưu tiên sửa sự cố. Dùng p95/p99 để phát hiện chậm; SLO latency chỉ nên đặt sau khi đo thực tế.


