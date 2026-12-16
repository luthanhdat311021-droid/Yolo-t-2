"""
Tầng 3 - Đánh giá rủi ro và Giải thích mô hình (XAI) + Tầng 4 - máy trạng thái cảnh báo.

Đặc trưng thủ công có ý nghĩa vật lý được dùng như HỆ LUẬT để kiểm chứng chéo kết quả
Skeleton GCN + Mamba và sinh lời giải thích cho cảnh báo (không học lại bằng XGBoost).
"""
import numpy as np

from data import CLASSES

FPS_DEFAULT = 15


def handcrafted_features(seq, fps=FPS_DEFAULT, conf_thr=0.3):
    """seq: (T, 17, 3) tọa độ ảnh (pixel hoặc chuẩn hóa). Trả về dict đặc trưng."""
    xy, conf = seq[..., :2], seq[..., 2]
    sh = xy[:, [5, 6]].mean(1)
    hip = xy[:, [11, 12]].mean(1)
    body = sh - hip
    # góc thân so với phương thẳng đứng (0° = đứng, 90° = nằm)
    angle = np.degrees(np.arctan2(np.abs(body[:, 0]), np.abs(body[:, 1]) + 1e-6))
    valid = conf >= conf_thr
    w = np.array([np.ptp(f[v, 0]) if v.sum() > 1 else 0 for f, v in zip(xy, valid)])
    h = np.array([np.ptp(f[v, 1]) if v.sum() > 1 else 1 for f, v in zip(xy, valid)])
    scale = np.median(h) + 1e-6
    hip_v = np.diff(hip[:, 1]) * fps / scale                    # vận tốc hông theo trục dọc (chiều cao/giây)
    joint_speed = np.linalg.norm(np.diff(xy, axis=0), axis=-1).mean(1) * fps / scale
    still = joint_speed < 0.15
    still_s = 0
    for s in still[::-1]:                                        # thời gian bất động liên tục ở cuối chuỗi
        if not s:
            break
        still_s += 1 / fps
    wrists = np.linalg.norm(np.diff(xy[:, [9, 10]], axis=0), axis=-1).mean(1) * fps / scale
    return {
        "goc_than_dau": float(angle[: max(len(angle) // 4, 1)].mean()),
        "goc_than_cuoi": float(angle[-max(len(angle) // 4, 1):].mean()),
        "van_toc_hong_max": float(hip_v.max()) if len(hip_v) else 0.0,
        "ti_le_hop_bao_cuoi": float((w / (h + 1e-6))[-1]),
        "thoi_gian_bat_dong_s": float(still_s),
        "nang_luong_co_tay": float(wrists.mean()) if len(wrists) else 0.0,
    }


def rule_check(cls_name, f, context=None):
    """Kiểm chứng chéo nhãn của Tầng 2. Trả về (điểm 0..1, danh sách lý do)."""
    context = context or {}
    reasons, score = [], 0.0
    if cls_name == "te_nga":
        if f["goc_than_cuoi"] - f["goc_than_dau"] > 40:
            score += .4; reasons.append(f"góc thân người tăng đột ngột {f['goc_than_dau']:.0f}°→{f['goc_than_cuoi']:.0f}°")
        if f["van_toc_hong_max"] > 0.8:
            score += .3; reasons.append(f"vận tốc hạ hông cao ({f['van_toc_hong_max']:.2f} chiều cao/giây)")
        if f["ti_le_hop_bao_cuoi"] > 1:
            score += .15; reasons.append("hộp bao nằm ngang (rộng/cao > 1)")
        if f["thoi_gian_bat_dong_s"] > 1:
            score += .15; reasons.append(f"bất động {f['thoi_gian_bat_dong_s']:.1f}s sau sự kiện")
    elif cls_name == "bat_dong_keo_dai":
        if f["goc_than_cuoi"] > 60:
            score += .4; reasons.append("tư thế nằm")
        lim = context.get("bat_dong_s", 15)
        score += .6 * min(f["thoi_gian_bat_dong_s"] / lim, 1)
        reasons.append(f"bất động {f['thoi_gian_bat_dong_s']:.1f}s / ngưỡng {lim}s")
    elif cls_name == "xo_xat":
        if f["nang_luong_co_tay"] > 1.0:
            score += .6; reasons.append(f"chuyển động tay mạnh, hỗn loạn ({f['nang_luong_co_tay']:.2f})")
        if context.get("khoang_cach_nguoi_gan_nhat", 9) < 1.0:
            score += .4; reasons.append("có người khác ở rất gần")
    elif cls_name == "lang_vang":
        t = context.get("thoi_gian_luu_tru_s", 0)
        score = min(t / context.get("nguong_luu_tru_s", 60), 1); reasons.append(f"lưu trú {t:.0f}s trong vùng")
    elif cls_name == "xam_nhap_vung_cam":
        if context.get("trong_vung_cam", False):
            score = 1.0; reasons.append("bàn chân nằm trong đa giác vùng cấm")
    return min(score, 1.0), reasons


def context_factor(context):
    c = 0.0
    if context.get("trong_vung_cam"): c += .5
    if context.get("ban_dem"): c += .3
    if context.get("so_nguoi", 0) > context.get("nguong_dong_nguoi", 15): c += .2
    return min(c, 1.0)


def explain(probs, seq, context=None, alpha=.35, beta=.5, gamma=.15, fps=FPS_DEFAULT):
    """probs: xác suất 6 lớp từ Tầng 2. Trả về R(t) = α·P_XAI + β·P_DL + γ·C và lời giải thích."""
    context = context or {}
    k = int(np.argmax(probs))
    name = CLASSES[k]
    if name == "binh_thuong":
        return {"lop": name, "R": 0.0, "P_DL": float(probs[k]), "P_XAI": 0.0, "giai_thich": []}
    f = handcrafted_features(seq, fps)
    p_xai, reasons = rule_check(name, f, context)
    p_dl = float(probs[k])
    R = alpha * p_xai + beta * p_dl + gamma * context_factor(context)
    agree = p_xai >= 0.5
    return {"lop": name, "R": round(R, 3), "P_DL": round(p_dl, 3), "P_XAI": round(p_xai, 3),
            "thong_nhat": agree, "dac_trung": f,
            "giai_thich": reasons if agree else ["hệ luật chưa xác nhận -> hạ mức để tránh cảnh báo giả"] + reasons}


class AlertStateMachine:
    """Tầng 4: chỉ cảnh báo khi R(t) vượt ngưỡng liên tục ≥ Tw giây; có trễ (hysteresis) khi hạ mức."""
    LEVELS = ["KHONG", "THAP", "TRUNG_BINH", "CAO"]

    def __init__(self, thr=(0.35, 0.55, 0.75), tw_s=2.5, release=0.1, fps=FPS_DEFAULT, ema=0.6):
        self.thr, self.need, self.release, self.ema = thr, int(tw_s * fps), release, ema
        self.r, self.count, self.level = 0.0, 0, 0

    def update(self, R):
        self.r = self.ema * self.r + (1 - self.ema) * R          # làm trơn R(t)
        target = sum(self.r >= t for t in self.thr)
        if target > self.level:
            self.count += 1
            if self.count >= self.need:
                self.level, self.count = target, 0
                return self.LEVELS[self.level]               # phát cảnh báo mới
        else:
            self.count = 0
            if self.level and self.r < self.thr[self.level - 1] - self.release:
                self.level -= 1
        return None
