# AnomalyGCN_Mamba_v2 — Phát hiện hành vi bất thường (theo đề cương đã sửa theo góp ý)

Thuật toán **3 tầng**: Trích xuất khung xương → Skeleton GCN + Mamba → Giải thích mô hình (XAI).

| Tầng | Công nghệ (đề cương) | File |
|---|---|---|
| 1 – Computer Vision | OpenCV, YOLO26-pose (đối chứng YOLO11-pose), ByteTrack, Kalman, chuẩn hóa hộp bao | `infer_video.py`, `data.py` |
| 2 – Deep Learning | **Skeleton GCN + Mamba hai chiều** (đề xuất) | `model.py` |
| 2 – Đối chứng | ST-GCN, CTR-GCN, GCN + Transformer, GCN + TCN (ablation bỏ Mamba) | `models.py` |
| 3 – XAI | Hệ luật đặc trưng thủ công (góc thân, vận tốc hạ hông, tỉ lệ hộp bao, thời gian bất động, năng lượng cổ tay, khoảng cách người); `R = α·P_DL + β·P_XAI`, α+β=1 hiệu chỉnh trên val; 3 mức Bình thường – Nghi ngờ – Bất thường; K cửa sổ liên tiếp | `xai_rules.py` |
| Đối chứng tầng 3 | Random Forest / SVM / XGBoost trên đặc trưng thủ công | `benchmark.py` |

**Lớp hành vi:** `binh_thuong`, `gan_giong_bat_thuong` (ngồi xổm, cúi nhặt đồ… – giảm báo động giả), `te_nga`, `bat_dong_keo_dai`, `xo_xat`.

Khác bản cũ `SkeletonGCN_Mamba`: bỏ lảng vảng/xâm nhập (chuyển sang hướng phát triển), thêm lớp gần giống bất thường, bỏ tầng cảnh báo (đề cương chỉ đánh giá thuật toán ngoại tuyến), công thức R chỉ còn 2 thành phần, thêm mô hình đối chứng + ablation + đo FLOPs/độ trễ, chia dữ liệu theo người.

## Cài đặt
```powershell
python -m venv .venv; .venv\Scripts\activate
pip install torch ultralytics opencv-python thop scikit-learn xgboost
```
(Có thể dùng lại `..\SkeletonGCN_Mamba\.venv`.)

## Chạy
```powershell
# 1. Kiểm tra toàn bộ pipeline + bảng so sánh trên dữ liệu tổng hợp
python benchmark.py --synthetic --epochs 15

# 2. Dữ liệu thật (NTU RGB+D, UR Fall, Le2i, video tự quay) - xem DATASETS.md của bản cũ, cùng convert_datasets.py
python convert_datasets.py split --inputs data/raw/ntu.npz data/raw/urfall.npz data/raw/le2i.npz --out data/public
python benchmark.py --data data/public --epochs 60          # bảng chương 4.3

# 3. Học chuyển giao: pre-train công khai -> fine-tune video tại trường
python train.py --data data/public --model gcn_mamba --out ckpt/pretrain.pt
python train.py --data data/school --model gcn_mamba --init ckpt/pretrain.pt --freeze-gcn 5 --lr 3e-4 --out ckpt/finetune.pt

# 4. Chạy trên video tự quay (CSV kết quả + video chỉ có khung xương)
python infer_video.py --source video.mp4 --ckpt ckpt/gcn_mamba.pt --save-video out.mp4 --skeleton-only
```

Kết quả: `results/benchmark.md` (bảng so sánh), `ckpt/xai_calibration.json` (α, β, ngưỡng), `results/<video>_events.csv`.

> Số liệu trên dữ liệu tổng hợp chỉ để kiểm tra code chạy đúng, **không** dùng làm kết quả nghiên cứu.

## Demo trên trình duyệt
```powershell
pip install fastapi uvicorn python-multipart
python demo_app.py --ckpt ckpt/gcn_mamba.pt      # mở http://127.0.0.1:8000
```
Tải video lên / nhập `0` (webcam) / `rtsp://...`; khung xương tô màu theo mức rủi ro, cột phải liệt kê sự kiện kèm lý do XAI.
