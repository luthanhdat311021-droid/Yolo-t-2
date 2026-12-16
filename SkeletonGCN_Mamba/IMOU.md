# Kết nối camera Imou

Hệ thống đọc camera Imou qua giao thức **RTSP** trong mạng LAN. Camera và máy tính hoặc Raspberry Pi phải cùng mạng Wi-Fi/router.

## 1. Thông tin cần có
| Thông tin | Lấy ở đâu |
|---|---|
| **IP camera** | Danh sách thiết bị trong trang quản lý router, hoặc mục thông tin thiết bị/mạng trong app Imou Life (nếu có). Nên đặt IP tĩnh hoặc DHCP reservation để IP không đổi. |
| **Tài khoản** | `admin` |
| **Mật khẩu** | **Safety Code** in trên tem dưới đáy camera. Nếu đã đổi mật khẩu thiết bị trong app thì dùng mật khẩu mới. |

URL RTSP (chuẩn Imou/Dahua):
```
rtsp://admin:<mật khẩu>@<IP>:554/cam/realmonitor?channel=1&subtype=1
```
- `subtype=1`: luồng phụ, độ phân giải thấp. Nên dùng luồng này vì đủ cho ước lượng tư thế và nhẹ cho thiết bị biên.
- `subtype=0`: luồng chính, nét hơn và nặng hơn (tùy chọn `--imou-main`).

## 2. Kiểm tra trước bằng VLC
VLC → Media → Open Network Stream → dán URL. Nếu VLC xem được thì hệ thống cũng đọc được.
Nếu không xem được:
- kiểm tra lại IP và mật khẩu;
- kiểm tra máy và camera có cùng mạng không;
- một số đời camera Imou mới có thể tắt hoặc không hỗ trợ RTSP. Hãy tra model camera, hoặc tìm tùy chọn RTSP/ONVIF trong app.

## 3. Chạy hệ thống
PowerShell (mật khẩu để trong biến môi trường, không ghi vào lệnh hay mã nguồn):
```powershell
$env:IMOU_PASSWORD = "<mật khẩu>"
.\.venv\Scripts\python infer_video.py --imou-ip 192.168.1.50 --ckpt ckpt/best.pt --cam-fps 20 --show --verbose
```
- `--cam-fps`: fps thật của camera (xem trong cài đặt video của app; thường 15-25). Script tự bỏ bớt khung để khớp với 15 fps mà mô hình được huấn luyện.
- Khi mất luồng (Wi-Fi chập chờn), script tự kết nối lại tối đa `--reconnect` lần (mặc định 10).
- Mỗi 150 khung, script in tốc độ xử lý (khung/giây) để theo dõi mục tiêu ≥ 5 FPS trên thiết bị biên.

## 4. Lưu ý về quyền riêng tư (theo đề cương)
Đề cương cam kết **không lưu video thô**. Camera Imou mặc định có thể ghi vào thẻ nhớ hoặc cloud của Imou. Khi thử nghiệm thực địa, nên tắt ghi hình thẻ nhớ/cloud trong app Imou Life. Hệ thống của đề tài chỉ xử lý khung xương và không lưu video.
