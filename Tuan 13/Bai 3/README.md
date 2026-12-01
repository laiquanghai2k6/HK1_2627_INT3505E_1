# Bài 3 - Prometheus, Grafana RED và cảnh báo




## Chạy và kiểm tra

Từ PowerShell ở thư mục này:

```powershell
Copy-Item .env.example .env
# Sửa GRAFANA_ADMIN_PASSWORD trong .env thành mật khẩu riêng.
docker compose up -d --build
docker compose ps
curl.exe -i http://127.0.0.1:9091/-/ready
curl.exe 'http://127.0.0.1:9091/api/v1/targets'
```
![Prometheus](../image/6.png)
![Grafana](../image/7.png)

![Prometheus](../image/8.png)
![Dashboard](../image/9.png)


## SLI, SLO và error budget

- SLI availability: số HTTP response không phải 5xx / tổng số HTTP response, chỉ tính request nghiệp vụ; không tính `/metrics` và health probe.
- SLO minh họa: 99,9% request nghiệp vụ không trả 5xx trong cửa sổ trượt 30 ngày, khi có tối thiểu 1000 request. Với 100.000 request đủ điều kiện, error budget là 100 request lỗi. Nếu đo availability theo thời gian liên tục 30 ngày thì 0,1% tương ứng tối đa 43,2 phút; đây là định nghĩa khác với SLI theo request.
- Chính sách: khi budget cạn, tạm dừng rollout và ưu tiên sửa sự cố. Dùng p95/p99 để phát hiện chậm; SLO latency chỉ nên đặt sau khi đo thực tế.


