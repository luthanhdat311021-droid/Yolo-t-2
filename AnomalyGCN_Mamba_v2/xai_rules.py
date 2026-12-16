"""
Tầng 3 - Đánh giá rủi ro và Giải thích mô hình (XAI) bằng HỆ LUẬT đặc trưng thủ công.

    - Đặc trưng có ý nghĩa vật lý (Bảng 2 đề cương): góc thân, vận tốc hạ hông, tỉ lệ hộp bao,
      thời gian bất động, năng lượng cổ tay, khoảng cách giữa hai người.
    - Hệ luật kiểm chứng chéo nhãn của Tầng 2 -> điểm P_XAI ∈ [0, 1] + danh sách lý do.
    - Tổng hợp:  R(t) = α·P_DL(t) + β·P_XAI(t),  α + β = 1  (α và ngưỡng hiệu chỉnh trên tập kiểm định).
    - Mức rủi ro: Bình thường - Nghi ngờ - Bất thường; mô hình và luật không thống nhất -> hạ một mức.
    - Kết luận "bất thường" chỉ khi R vượt ngưỡng trong K cửa sổ liên tiếp (RiskTracker).
"""
import numpy as np

from data import ABNORMAL, CLASSES, RISK_LEVELS

FPS_DEFAULT = 15


def handcrafted_features(seq, fps=FPS_DEFAULT, conf_thr=0.3, other=None):
    """seq: (T, 17, 3) (pixel hoặc đã chuẩn hóa). other: (T, 17, 3) người gần nhất hoặc None."""
    xy, conf = seq[..., :2], seq[..., 2]
    sh, hip = xy[:, [5, 6]].mean(1), xy[:, [11, 12]].mean(1)
    body = sh - hip
    angle = np.degrees(np.arctan2(np.abs(body[:, 0]), np.abs(body[:, 1]) + 1e-6))   # 0° đứng, 90° nằm
    valid = conf >= conf_thr
    w = np.array([np.ptp(f[v, 0]) if v.sum() > 1 else 0 for f, v in zip(xy, valid)])
    h = np.array([np.ptp(f[v, 1]) if v.sum() > 1 else 1 for f, v in zip(xy, valid)])
    scale = max(np.median(np.maximum(w, h)), 1e-6)
    hip_v = np.diff(hip[:, 1]) * fps / scale
    joint_speed = np.linalg.norm(np.diff(xy, axis=0), axis=-1).mean(1) * fps / scale
    still_s = 0.0
    for s in (joint_speed < 0.15)[::-1]:
        if not s:
            break
        still_s += 1 / fps
    wrists = np.linalg.norm(np.diff(xy[:, [9, 10]], axis=0), axis=-1).mean(1) * fps / scale
    q = max(len(angle) // 4, 1)
    dist = 9.0
    if other is not None and other[..., 2].any():
        dist = float(np.min(np.linalg.norm(hip - other[:, [11, 12], :2].mean(1), axis=-1)) / scale)
    return {
        "goc_than_dau": float(angle[:q].mean()),
        "goc_than_cuoi": float(angle[-q:].mean()),
        "van_toc_hong_max": float(hip_v.max()) if len(hip_v) else 0.0,
        "ti_le_hop_bao_cuoi": float((w / (h + 1e-6))[-q:].mean()),
        "thoi_gian_bat_dong_s": float(still_s),
        "nang_luong_co_tay": float(wrists.mean()) if len(wrists) else 0.0,
        "khoang_cach_nguoi": dist,
    }


FEATURE_NAMES = list(handcrafted_features(np.random.rand(8, 17, 3)).keys())


# Ngưỡng luật mặc định - được hiệu chỉnh lại trên tập kiểm định bằng calibrate_rules()
TH = {"delta_goc": 40, "v_hong": 0.8, "goc_nam": 60, "bat_dong_s": 1.0, "bat_dong_dai_s": 2.0,
      "co_tay": 1.0, "gan": 1.0}


def rule_check(cls_name, f, th=TH):
    """Kiểm chứng chéo một nhãn. Trả về (P_XAI ∈ [0,1], các lý do)."""
    reasons, s = [], 0.0
    if cls_name == "te_nga":
        if f["goc_than_cuoi"] - f["goc_than_dau"] > th["delta_goc"]:
            s += .4; reasons.append(f"góc thân tăng đột ngột {f['goc_than_dau']:.0f}°→{f['goc_than_cuoi']:.0f}°")
        if f["van_toc_hong_max"] > th["v_hong"]:
            s += .3; reasons.append(f"vận tốc hạ hông cao ({f['van_toc_hong_max']:.2f} chiều cao/giây)")
        if f["ti_le_hop_bao_cuoi"] > 1:
            s += .15; reasons.append("hộp bao nằm ngang (rộng/cao > 1)")
        if f["thoi_gian_bat_dong_s"] > th["bat_dong_s"]:
            s += .15; reasons.append(f"bất động {f['thoi_gian_bat_dong_s']:.1f}s sau sự kiện")
    elif cls_name == "bat_dong_keo_dai":
        if f["goc_than_cuoi"] > th["goc_nam"]:
            s += .4; reasons.append(f"tư thế nằm (góc thân {f['goc_than_cuoi']:.0f}°)")
        r = min(f["thoi_gian_bat_dong_s"] / th["bat_dong_dai_s"], 1)
        s += .6 * r; reasons.append(f"bất động {f['thoi_gian_bat_dong_s']:.1f}s / ngưỡng {th['bat_dong_dai_s']}s")
    elif cls_name == "xo_xat":
        if f["nang_luong_co_tay"] > th["co_tay"]:
            s += .6; reasons.append(f"chuyển động tay mạnh, hỗn loạn ({f['nang_luong_co_tay']:.2f})")
        if f["khoang_cach_nguoi"] < th["gan"]:
            s += .4; reasons.append(f"người khác ở rất gần ({f['khoang_cach_nguoi']:.2f} chiều cao)")
    return min(s, 1.0), reasons


def rules_only_predict(f, th=TH):
    """Dùng riêng hệ luật làm bộ phân lớp (để so sánh/ablation): lớp bất thường có điểm cao nhất ≥ 0.5."""
    scores = {c: rule_check(c, f, th)[0] for c in ("te_nga", "bat_dong_keo_dai", "xo_xat")}
    c = max(scores, key=scores.get)
    return CLASSES.index(c) if scores[c] >= 0.5 else 0


def assess(probs, seq, other=None, alpha=0.6, thr=(0.4, 0.65), fps=FPS_DEFAULT, th=TH):
    """
    probs: xác suất các lớp từ Tầng 2;  seq: (T,17,3) của người đang xét.
    Trả về dict: lớp, P_DL, P_XAI, R, mức rủi ro, lời giải thích.
    """
    k = int(np.argmax(probs))
    p_dl = float(sum(probs[i] for i in ABNORMAL))                   # xác suất "bất thường" từ mô hình
    k_ab = ABNORMAL[int(np.argmax([probs[i] for i in ABNORMAL]))]   # lớp bất thường khả dĩ nhất
    f = handcrafted_features(seq, fps, other=other)
    p_xai, reasons = rule_check(CLASSES[k_ab], f, th)
    R = alpha * p_dl + (1 - alpha) * p_xai
    level = int(R >= thr[0]) + int(R >= thr[1])
    agree = (p_dl >= 0.5) == (p_xai >= 0.5)
    if not agree and level > 0:
        level -= 1
        reasons = ["mô hình và hệ luật KHÔNG thống nhất -> hạ một mức để giảm cảnh báo giả"] + reasons
    return {"lop_dl": CLASSES[k], "lop_nghi_ngo": CLASSES[k_ab], "P_DL": round(p_dl, 3), "P_XAI": round(p_xai, 3),
            "R": round(R, 3), "muc": RISK_LEVELS[level], "muc_id": level, "thong_nhat": agree,
            "dac_trung": {a: round(b, 3) for a, b in f.items()}, "giai_thich": reasons}


class RiskTracker:
    """Kết luận 'Bất thường' khi mức rủi ro cao nhất được duy trì K cửa sổ liên tiếp (mỗi ID một bộ)."""

    def __init__(self, k=3):
        self.k, self.count, self.active = k, 0, False

    def update(self, level_id):
        self.count = self.count + 1 if level_id == 2 else 0
        new = self.count >= self.k and not self.active
        self.active = self.count >= self.k
        return new


def calibrate(p_dl, p_xai, y_abn, alphas=np.linspace(0, 1, 11), thrs=np.linspace(.2, .9, 15)):
    """Chọn α (β = 1-α) và ngưỡng 'Bất thường' tối đa F1 nhị phân trên tập kiểm định."""
    best = (-1, 0.5, 0.5)
    for a in sorted(alphas, key=lambda v: abs(v - 0.5)):          # hòa điểm -> ưu tiên cân bằng DL và luật
        R = a * p_dl + (1 - a) * p_xai
        for t in thrs:
            pred = R >= t
            tp = (pred & y_abn).sum(); fp = (pred & ~y_abn).sum(); fn = (~pred & y_abn).sum()
            f1 = 2 * tp / max(2 * tp + fp + fn, 1)
            if f1 > best[0]:
                best = (f1, float(a), float(t))
    return {"f1": round(best[0], 4), "alpha": round(best[1], 2), "beta": round(1 - best[1], 2), "thr": round(best[2], 3)}
