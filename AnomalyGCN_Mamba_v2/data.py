"""
Tiền xử lý chuỗi khung xương (cuối Tầng 1) + Dataset huấn luyện.

Định dạng một mẫu: mảng float32 (C=3, T, V=17, M)  - (x, y, conf)
Định dạng tập dữ liệu: thư mục chứa  X.npy  (N, 3, T, 17, M)  và  y.npy  (N,)
"""
import numpy as np
import torch
from torch.utils.data import Dataset

# Theo đề cương đã sửa: 3 nhóm bất thường + bình thường + lớp "gần giống bất thường"
# (ngồi xổm, cúi nhặt đồ, nằm nghỉ chủ động...) để giảm báo động giả.
CLASSES = ["binh_thuong", "gan_giong_bat_thuong", "te_nga", "bat_dong_keo_dai", "xo_xat"]
ABNORMAL = [2, 3, 4]          # chỉ số các lớp bất thường -> P_DL = tổng xác suất các lớp này
RISK_LEVELS = ["Binh thuong", "Nghi ngo", "Bat thuong"]


# --------------------------- Kalman: làm mượt quỹ đạo & nội suy khớp khuyết ---------------------------
class KeypointKalman:
    """Bộ lọc Kalman vận tốc hằng cho từng khớp (x, y). Khớp có conf thấp -> chỉ dự đoán (nội suy)."""

    def __init__(self, num_joints=17, q=1e-3, r=1e-2, conf_thr=0.3):
        self.V, self.q, self.r, self.thr = num_joints, q, r, conf_thr
        self.F = np.array([[1, 1], [0, 1]], dtype=np.float64)
        self.H = np.array([[1, 0]], dtype=np.float64)
        self.state = None  # (V, 2 trục, 2 [vị trí, vận tốc])
        self.P = None

    def step(self, kp):
        """kp: (V, 3) x, y, conf  ->  (V, 3) đã làm mượt."""
        kp = kp.astype(np.float64).copy()
        if self.state is None:
            self.state = np.zeros((self.V, 2, 2))
            self.state[:, :, 0] = kp[:, :2]
            self.P = np.tile(np.eye(2), (self.V, 2, 1, 1))
            return kp
        Q, R = self.q * np.eye(2), self.r
        for v in range(self.V):
            for a in range(2):
                s, P = self.state[v, a], self.P[v, a]
                s = self.F @ s
                P = self.F @ P @ self.F.T + Q
                if kp[v, 2] >= self.thr:  # có quan sát -> cập nhật
                    S = self.H @ P @ self.H.T + R
                    K = P @ self.H.T / S
                    s = s + (K * (kp[v, a] - self.H @ s)).ravel()
                    P = (np.eye(2) - K @ self.H) @ P
                self.state[v, a], self.P[v, a] = s, P
                kp[v, a] = s[0]
        return kp


def kalman_smooth_sequence(seq):
    """seq: (T, V, 3) -> (T, V, 3)"""
    kf = KeypointKalman(seq.shape[1])
    return np.stack([kf.step(f) for f in seq])


# --------------------------- Chuẩn hóa theo hộp bao ---------------------------
def normalize_by_bbox(seq, conf_thr=0.3):
    """seq: (T, V, 3). Dịch về tâm hông, chia theo chiều cao hộp bao -> bất biến vị trí/khoảng cách camera."""
    seq = seq.copy()
    valid = seq[..., 2] >= conf_thr
    if valid.sum() == 0:
        return seq
    xy = seq[..., :2][valid]
    h = max(xy[:, 1].max() - xy[:, 1].min(), xy[:, 0].max() - xy[:, 0].min(), 1e-6)
    hip = seq[:, [11, 12], :2].mean(1, keepdims=True)  # (T,1,2)
    center = hip[0:1]  # tâm hông khung đầu -> giữ được chuyển động rơi/dịch chuyển
    seq[..., :2] = (seq[..., :2] - center) / h
    seq[~valid, :2] = 0
    return seq


def to_model_input(track_seqs, T=48):
    """track_seqs: list M chuỗi (T_i, V, 3) -> tensor (3, T, V, M)."""
    out = []
    for s in track_seqs:
        s = normalize_by_bbox(kalman_smooth_sequence(s))
        if len(s) < T:
            s = np.concatenate([s, np.repeat(s[-1:], T - len(s), 0)])
        out.append(s[-T:].transpose(2, 0, 1))  # (3, T, V)
    return np.stack(out, -1).astype(np.float32)


# --------------------------- Tăng cường dữ liệu ---------------------------
def augment(x, rng):
    """x: (3, T, V, M). Xoay, co giãn, nhiễu, lật trái-phải."""
    x = x.copy()
    ang = rng.uniform(-0.3, 0.3)
    R = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]])
    x[:2] = np.einsum("ij,jtvm->itvm", R, x[:2]) * rng.uniform(0.85, 1.15)
    x[:2] += rng.normal(0, 0.01, x[:2].shape)
    if rng.random() < 0.5:
        x[0] = -x[0]
        perm = [0, 2, 1, 4, 3, 6, 5, 8, 7, 10, 9, 12, 11, 14, 13, 16, 15]
        x = x[:, :, perm]
    return x.astype(np.float32)


class SkeletonDataset(Dataset):
    def __init__(self, root=None, X=None, y=None, train=True, seed=0):
        if root is not None:
            X, y = np.load(f"{root}/X.npy"), np.load(f"{root}/y.npy")
        self.X, self.y, self.train = X.astype(np.float32), y.astype(np.int64), train
        self.rng = np.random.default_rng(seed)

    def __len__(self):
        return len(self.y)

    def __getitem__(self, i):
        x = augment(self.X[i], self.rng) if self.train else self.X[i]
        return torch.from_numpy(x), int(self.y[i])


# --------------------------- Dữ liệu tổng hợp (chỉ để chạy thử pipeline) ---------------------------
_STAND = np.array([[0, -0.9], [-.05, -.93], [.05, -.93], [-.1, -.9], [.1, -.9], [-.2, -.7], [.2, -.7],
                   [-.25, -.4], [.25, -.4], [-.25, -.15], [.25, -.15], [-.12, 0], [.12, 0],
                   [-.12, .4], [.12, .4], [-.12, .8], [.12, .8]])


def _person(rng, T, kind):
    seq = np.zeros((T, 17, 3))
    base = _STAND * rng.uniform(.9, 1.1)
    pos = np.array([rng.uniform(-1, 1), 0.0])
    speed = rng.uniform(.6, 1.4)
    t0 = rng.uniform(.3, .5)
    for t in range(T):
        p, f = base.copy(), t / (T - 1)
        if kind == 0:    # bình thường: đi bộ
            pos = pos + [0.03 * speed, 0]; p[13:, 1] += 0.05 * np.sin(t * 0.6) * np.array([1, -1, 1, -1])
        elif kind == 1:  # gần giống: ngồi xổm / cúi nhặt đồ rồi đứng lên (hông hạ chậm, thân KHÔNG nằm ngang)
            d = np.sin(np.clip((f - t0) / .5, 0, 1) * np.pi) * .35
            p[:13, 1] += d; p[13:15, 1] += d / 2
            p[:11, 0] += d * .3
        elif kind == 2:  # té ngã: xoay thân 90° nhanh rồi nằm yên
            a = np.clip((f - t0) / (.15 * speed), 0, 1) * np.pi / 2
            R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
            p = (p - [0, .8]) @ R.T + [0, .8]
        elif kind == 3:  # nằm bất động kéo dài
            p = p @ np.array([[0, -1], [1, 0]]).T + [0, .8]
        elif kind == 4:  # xô xát: tay vung mạnh, hỗn loạn
            p[7:11] += rng.normal(0, .15, (4, 2)); pos = pos + rng.normal(0, .03, 2)
        seq[t, :, :2] = p + pos + rng.normal(0, .01, (17, 2))
        seq[t, :, 2] = rng.uniform(.6, 1, 17)
    return seq


def make_synthetic(n_per_class=60, T=48, M=2, seed=0, n_subjects=10):
    """Trả về X (N,3,T,17,M), y (N,), group (N,) - group = 'người' giả lập để chia theo người."""
    rng = np.random.default_rng(seed)
    X, y, g = [], [], []
    for c in range(len(CLASSES)):
        for _ in range(n_per_class):
            persons = [_person(rng, T, c)]
            other = 4 if c == 4 else 0
            persons.append(_person(rng, T, other) if (c == 4 or rng.random() < .3) else np.zeros((T, 17, 3)))
            persons = [normalize_by_bbox(kalman_smooth_sequence(p)) if p[..., 2].any() else p for p in persons[:M]]
            X.append(np.stack([p.transpose(2, 0, 1) for p in persons], -1)); y.append(c)
            g.append(f"P{rng.integers(n_subjects):02d}")
    return np.array(X, np.float32), np.array(y), np.array(g)


def split_by_group(group, val_ratio=0.2, seed=0):
    """Chia train/val THEO NGƯỜI (không người nào xuất hiện ở cả hai tập) - tránh đánh giá quá lạc quan."""
    ug = np.unique(group)
    rng = np.random.default_rng(seed)
    rng.shuffle(ug)
    n_val = max(1, int(round(len(ug) * val_ratio)))
    val_g = set(ug[:n_val])
    m = np.array([x in val_g for x in group])
    return np.where(~m)[0], np.where(m)[0]
