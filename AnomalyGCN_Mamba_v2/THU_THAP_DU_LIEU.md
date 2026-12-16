# Thu thập dữ liệu thật bằng camera Imou → huấn luyện

## 0. Chuẩn bị camera (xem thêm IMOU.md)
- Máy tính và camera **cùng mạng Wi-Fi/router**.
- Lấy **IP camera** (trang quản lý router hoặc app Imou Life) và **mật khẩu** = Safety Code trên tem đáy camera (hoặc mật khẩu đã đổi).
- Thử trước trong VLC: `rtsp://admin:<mật khẩu>@<IP>:554/cam/realmonitor?channel=1&subtype=1`
- Đặt camera cao 2–2,5 m, góc chéo, **thấy trọn người từ đầu đến chân** (mô hình cần hông, chân). Trải đệm khi diễn té ngã.

## 1. Quay và gán nhãn (mỗi người diễn một mã riêng)
```powershell
$env:IMOU_PASSWORD = "<Safety Code>"
python thu_thap_imou.py --imou-ip 192.168.1.50 --subject SV01
```
Nhấn phím chọn nhãn để bắt đầu quay → người diễn thực hiện → nhấn **SPACE** để lưu (BACKSPACE hủy, q thoát):

| Phím | Nhãn | Gợi ý kịch bản (mỗi đoạn 3–10 giây) |
|---|---|---|
| 1 | binh_thuong | đi, đứng, ngồi xuống ghế, đi chậm |
| 2 | gan_giong_bat_thuong | ngồi xổm, cúi nhặt đồ, buộc dây giày, đùa vỗ vai |
| 3 | te_nga | ngã trước/sau/ngang, trượt ngã khi đi, ngã từ ghế |
| 4 | bat_dong_keo_dai | nằm yên trên sàn ≥ 5 giây (quay khác góc, khác tư thế) |
| 5 | xo_xat | 2 người xô đẩy, vung tay (diễn nhẹ, an toàn) |

Mục tiêu: **≥ 8–10 người diễn**, mỗi người mỗi nhãn 10–20 đoạn, đổi vị trí/quần áo/ánh sáng. Thêm người: chạy lại với `--subject SV02`, … (file CSV được nối tiếp).

## 2. Chuyển video → khung xương, rồi xóa video gốc
```powershell
python convert_datasets.py video --csv data/school_labels.csv --out data/raw/school.npz
python convert_datasets.py split --inputs data/raw/school.npz --out data/school
Remove-Item -Recurse data/school_videos     # quyền riêng tư: chỉ giữ khung xương
```
`split` chia train/val **theo người** (mã `--subject`).

## 3. Huấn luyện
Tốt nhất: pre-train dữ liệu công khai (DATASETS.md) rồi fine-tune dữ liệu tại trường:
```powershell
python train.py --data data/public --model gcn_mamba --out ckpt/pretrain.pt
python train.py --data data/school --model gcn_mamba --init ckpt/pretrain.pt --freeze-gcn 5 --lr 3e-4 --out ckpt/finetune.pt
```
Chỉ có dữ liệu tại trường: `python train.py --data data/school --model gcn_mamba --out ckpt/school.pt`

So sánh các mô hình + hiệu chỉnh α/ngưỡng XAI: `python benchmark.py --data data/school --epochs 60`

## 4. Chạy demo với mô hình mới, xem trực tiếp camera Imou
```powershell
python demo_app.py --ckpt ckpt/finetune.pt
```
Ô nguồn nhập: `rtsp://admin:<mật khẩu>@<IP>:554/cam/realmonitor?channel=1&subtype=1`
