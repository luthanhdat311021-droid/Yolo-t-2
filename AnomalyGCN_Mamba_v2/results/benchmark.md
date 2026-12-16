# Kết quả so sánh mô hình

Dữ liệu: tổng hợp (chỉ để kiểm tra pipeline) | train 235 / val 65 (chia theo người) | 10 epoch | thiết bị cpu

## 1. Tầng 2 - Skeleton GCN + Mamba và các mô hình cơ sở

| Mô hình | Accuracy | Macro-F1 | ROC-AUC | Tham số (M) | GFLOPs | Độ trễ (ms/mẫu) |
|---|---|---|---|---|---|---|
| gcn_mamba | 1.000 | 1.000 | 1.000 | 1.07 | 1.175 | 27.1 |
| stgcn | 1.000 | 1.000 | 1.000 | 1.26 | 1.693 | 10.2 |
| ctrgcn | 1.000 | 1.000 | 1.000 | 0.57 | 0.945 | 26.5 |
| gcn_transformer | 1.000 | 1.000 | 1.000 | 0.90 | 1.159 | 15.5 |
| gcn_tcn | 1.000 | 1.000 | 1.000 | 0.90 | 1.161 | 16.9 |

`gcn_tcn` = ablation bỏ khối Mamba; `gcn_transformer` = thay Mamba bằng Transformer.

## 2. Tầng 3 - XAI (phát hiện bất thường nhị phân trên tập val)

| Phương pháp | F1 | ROC-AUC |
|---|---|---|
| Chỉ DL (gcn_mamba), ngưỡng 0.5 | 1.000 | 1.000 |
| Chỉ hệ luật XAI | 1.000 | 1.000 |
| DL + XAI (α=0.5, β=0.5, ngưỡng=0.35) | 1.000 | 1.000 |
| Random Forest (đặc trưng thủ công) | 1.000 | 1.000 |
| SVM RBF (đặc trưng thủ công) | 1.000 | 1.000 |
| XGBoost (đặc trưng thủ công) | 1.000 | 1.000 |

## 3. Ma trận nhầm lẫn (gcn_mamba)

Hàng = thật, cột = dự đoán: binh_thuong, gan_giong_bat_thuong, te_nga, bat_dong_keo_dai, xo_xat

```
  13    0    0    0    0
   0   13    0    0    0
   0    0   10    0    0
   0    0    0   12    0
   0    0    0    0   17
```