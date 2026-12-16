# Chuẩn bị dữ liệu cho Skeleton GCN + Mamba

Tất cả dữ liệu được đưa về cùng một định dạng: cửa sổ 48 khung @ 15 fps (≈ 3,2 s), 17 khớp COCO,
tối đa 2 người, đã qua Kalman + chuẩn hóa hộp bao — **giống hệt lúc chạy webcam/RTSP** để tránh lệch miền.

| Bộ dữ liệu | Cách lấy khung xương | Lớp đóng góp |
|---|---|---|
| NTU RGB+D 60/120 | đọc sẵn `.skeleton` (Kinect 25 khớp → COCO 17) | té ngã, xô xát, bình thường |
| UR Fall Detection | chạy YOLO26-pose trên ảnh RGB cam0 | té ngã, bất động kéo dài, bình thường |
| Le2i Fall Detection | chạy YOLO26-pose trên video `.avi` | té ngã, bất động kéo dài, bình thường |
| Video tự quay tại trường | chạy YOLO26-pose, nhãn từ file CSV | mọi lớp (đặc biệt gần giống bất thường: ngồi xổm, cúi nhặt đồ) |

> Lảng vảng và xâm nhập vùng cấm không có trong các bộ công khai → phải lấy từ video tự quay
> (và được hệ luật XAI theo ROI/thời gian lưu trú hỗ trợ ở Tầng 3).

## 1. NTU RGB+D
Đăng ký và tải tại trang ROSE Lab (NTU Singapore), chỉ cần gói **skeleton** (`nturgbd_skeletons_s001_to_s017.zip`).
```
D:/NTU/nturgb+d_skeletons/S001C001P001R001A043.skeleton ...
```
```
python convert_datasets.py ntu --root D:/NTU/nturgb+d_skeletons --missing-list NTU_RGBD_samples_with_missing_skeletons.txt --out data/raw/ntu.npz
```
Ánh xạ mã hành động → lớp nằm ở `NTU_ACTIONS` trong `convert_datasets.py` (A043 → té ngã; A050-A052 → xô xát; …).

## 2. UR Fall Detection
Tải các file `fall-XX-cam0-rgb.zip`, `adl-XX-cam0-rgb.zip` và `urfall-cam0-falls.csv` (cột 3: -1 chưa nằm, 0 đang ngã, 1 nằm). Giải nén:
```
D:/URFall/fall-01-cam0-rgb/fall-01-cam0-rgb-001.png ...
D:/URFall/adl-01-cam0-rgb/...
D:/URFall/urfall-cam0-falls.csv
```
```
python convert_datasets.py urfall --root D:/URFall --out data/raw/urfall.npz
```

## 3. Le2i Fall Detection
```
D:/Le2i/Coffee_room_01/Videos/video (1).avi
D:/Le2i/Coffee_room_01/Annotation_files/video (1).txt   (dòng 1 = khung bắt đầu ngã, dòng 2 = khung kết thúc; 0 0 = không ngã)
```
```
python convert_datasets.py le2i --root D:/Le2i --out data/raw/le2i.npz
```

## 4. Video tự quay tại trường
Tạo `data/school_labels.csv` (UTF-8). Mỗi dòng là một đoạn video chỉ chứa một hành vi:
```
video,label,start_frame,end_frame,subject
D:/school/hanhlang_01.mp4,binh_thuong,0,900,sv01
D:/school/hanhlang_01.mp4,te_nga,910,1010,sv01
D:/school/lophoc_03.mp4,xo_xat,120,400,sv02
D:/school/cuasau_02.mp4,xam_nhap_vung_cam,0,600,sv03
```
`label` ∈ `binh_thuong, te_nga, bat_dong_keo_dai, xo_xat, lang_vang, xam_nhap_vung_cam`; `subject` = mã người diễn.
```
python convert_datasets.py video --csv data/school_labels.csv --out data/raw/school.npz
```

## 5. Gộp, chia train/val theo người, rồi huấn luyện (Transfer Learning)
```
python convert_datasets.py split --inputs data/raw/ntu.npz data/raw/urfall.npz data/raw/le2i.npz --out data/public
python convert_datasets.py split --inputs data/raw/school.npz --out data/school

python train.py --data data/public --out ckpt/pretrain.pt
python train.py --data data/school --init ckpt/pretrain.pt --freeze-gcn 5 --lr 3e-4 --out ckpt/finetune.pt
```
Khung xương trích từ video được lưu cache ở `data/cache/`, chạy lại không phải trích lại.
Trích khung xương trên CPU khá chậm (~10-20 khung/giây); nên cài PyTorch bản CUDA để dùng GPU RTX 3050.
