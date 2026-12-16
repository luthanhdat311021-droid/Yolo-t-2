"""
Tầng 2 - Deep Learning: Skeleton GCN + Mamba (đóng góp khoa học cốt lõi của đề tài).

Luồng xử lý:
    Chuỗi khung xương X ∈ R^(N, C, T, V, M)   (C=3: x, y, conf; V=17 khớp COCO; M = số người)
      → Skeleton GCN (học quan hệ KHÔNG GIAN giữa các khớp, đồ thị cố định + đồ thị thích nghi)
      → gộp theo khớp → chuỗi đặc trưng (N, T', D)
      → Mamba hai chiều (học phụ thuộc THỜI GIAN chọn lọc, độ phức tạp tuyến tính theo T)
      → embedding (128-256 chiều) + xác suất các lớp hành vi

Mamba được cài bằng PyTorch thuần (chạy được trên CPU / Windows / Raspberry Pi).
Nếu máy có CUDA và cài gói `mamba-ssm`, đặt use_official_mamba=True để dùng kernel chính thức.
"""
import math
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

# ---------------------------------------------------------------------------
# 1. Đồ thị khung xương COCO-17 (định dạng đầu ra của YOLO26-pose / YOLO11-pose)
# ---------------------------------------------------------------------------
COCO_KEYPOINTS = [
    "nose", "left_eye", "right_eye", "left_ear", "right_ear",
    "left_shoulder", "right_shoulder", "left_elbow", "right_elbow",
    "left_wrist", "right_wrist", "left_hip", "right_hip",
    "left_knee", "right_knee", "left_ankle", "right_ankle",
]
NUM_JOINTS = 17
# (con, cha) - hướng vào tâm cơ thể; tâm quy ước là trung điểm vai/hông (nối qua khớp 5,6,11,12)
COCO_EDGES = [
    (1, 0), (2, 0), (3, 1), (4, 2),            # đầu
    (0, 5), (0, 6),                             # đầu - vai
    (7, 5), (9, 7), (8, 6), (10, 8),            # tay
    (11, 5), (12, 6), (6, 5), (12, 11),         # thân
    (13, 11), (15, 13), (14, 12), (16, 14),     # chân
]


def _normalize(A):
    d = A.sum(0)
    d_inv = np.divide(1.0, d, out=np.zeros_like(d), where=d > 0)
    return A @ np.diag(d_inv)


def build_adjacency(num_nodes=NUM_JOINTS, edges=COCO_EDGES):
    """Chia đồ thị thành 3 tập (tự nối, hướng vào, hướng ra) như ST-GCN [5]."""
    I = np.eye(num_nodes)
    inward = np.zeros((num_nodes, num_nodes))
    for i, j in edges:
        inward[j, i] = 1
    outward = inward.T
    A = np.stack([I, _normalize(inward), _normalize(outward)])
    return torch.tensor(A, dtype=torch.float32)  # (K=3, V, V)


# ---------------------------------------------------------------------------
# 2. Skeleton GCN
# ---------------------------------------------------------------------------
class AdaptiveGraphConv(nn.Module):
    """Tích chập đồ thị không gian: A_cố_định + B_học_được + C_phụ_thuộc_dữ_liệu (kiểu 2s-AGCN/CTR-GCN)."""

    def __init__(self, in_c, out_c, A, embed_ratio=4):
        super().__init__()
        K, V, _ = A.shape
        self.K = K
        self.register_buffer("A", A)
        self.B = nn.Parameter(torch.zeros(K, V, V))           # đồ thị thích nghi toàn cục
        inter = max(out_c // embed_ratio, 8)
        self.theta = nn.ModuleList([nn.Conv2d(in_c, inter, 1) for _ in range(K)])
        self.phi = nn.ModuleList([nn.Conv2d(in_c, inter, 1) for _ in range(K)])
        self.conv = nn.ModuleList([nn.Conv2d(in_c, out_c, 1) for _ in range(K)])
        self.alpha = nn.Parameter(torch.zeros(1))              # trọng số đồ thị theo mẫu
        self.bn = nn.BatchNorm2d(out_c)
        self.down = nn.Identity() if in_c == out_c else nn.Sequential(nn.Conv2d(in_c, out_c, 1), nn.BatchNorm2d(out_c))

    def forward(self, x):                                      # x: (N, C, T, V)
        N, C, T, V = x.shape
        out = 0
        for k in range(self.K):
            q = self.theta[k](x).mean(2)                       # (N, c', V)
            p = self.phi[k](x).mean(2)
            Ck = torch.tanh(q.unsqueeze(-1) - p.unsqueeze(-2)).mean(1)   # (N, V, V) đồ thị theo mẫu
            Ak = self.A[k] + self.B[k] + self.alpha * Ck       # (N, V, V)
            out = out + torch.einsum("nctv,nvw->nctw", self.conv[k](x), Ak)
        return F.relu(self.bn(out) + self.down(x))


class TemporalConv(nn.Module):
    def __init__(self, c, kernel=9, stride=1, dropout=0.1):
        super().__init__()
        pad = (kernel - 1) // 2
        self.net = nn.Sequential(
            nn.Conv2d(c, c, (kernel, 1), (stride, 1), (pad, 0)),
            nn.BatchNorm2d(c),
            nn.Dropout(dropout),
        )

    def forward(self, x):
        return self.net(x)


class STGCNBlock(nn.Module):
    def __init__(self, in_c, out_c, A, stride=1, residual=True, dropout=0.1):
        super().__init__()
        self.gcn = AdaptiveGraphConv(in_c, out_c, A)
        self.tcn = TemporalConv(out_c, stride=stride, dropout=dropout)
        if not residual:
            self.res = lambda x: 0
        elif in_c == out_c and stride == 1:
            self.res = nn.Identity()
        else:
            self.res = nn.Sequential(nn.Conv2d(in_c, out_c, 1, (stride, 1)), nn.BatchNorm2d(out_c))

    def forward(self, x):
        return F.relu(self.tcn(self.gcn(x)) + self.res(x))


class SkeletonGCN(nn.Module):
    """Bộ mã hóa không gian: (N, C, T, V) -> (N, D, T', V)."""

    def __init__(self, in_c=3, channels=(64, 64, 128, 128), strides=(1, 1, 2, 1), dropout=0.1):
        super().__init__()
        A = build_adjacency()
        self.data_bn = nn.BatchNorm1d(in_c * NUM_JOINTS)
        layers, c = [], in_c
        for i, (oc, s) in enumerate(zip(channels, strides)):
            layers.append(STGCNBlock(c, oc, A, stride=s, residual=i > 0, dropout=dropout))
            c = oc
        self.layers = nn.Sequential(*layers)
        self.out_channels = c

    def forward(self, x):
        N, C, T, V = x.shape
        x = self.data_bn(x.permute(0, 1, 3, 2).reshape(N, C * V, T)).reshape(N, C, V, T).permute(0, 1, 3, 2)
        return self.layers(x)


# ---------------------------------------------------------------------------
# 3. Mamba (Selective State Space Model, Gu & Dao 2023 [6]) - bản PyTorch thuần
# ---------------------------------------------------------------------------
class RMSNorm(nn.Module):
    def __init__(self, d, eps=1e-5):
        super().__init__()
        self.eps = eps
        self.w = nn.Parameter(torch.ones(d))

    def forward(self, x):
        return x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + self.eps) * self.w


class MambaBlock(nn.Module):
    """
    x -> in_proj -> [u, z]
    u -> conv1d nhân quả -> SiLU -> các tham số chọn lọc (Δ, B, C phụ thuộc đầu vào)
       -> quét trạng thái: h_t = exp(Δ_t A) h_{t-1} + Δ_t B_t u_t ;  y_t = C_t h_t + D u_t
    y * SiLU(z) -> out_proj
    Độ phức tạp O(T) theo độ dài chuỗi (khác O(T^2) của Transformer).
    """

    def __init__(self, d_model, d_state=16, d_conv=4, expand=2):
        super().__init__()
        d_inner = expand * d_model
        self.d_inner, self.d_state = d_inner, d_state
        self.dt_rank = math.ceil(d_model / 16)
        self.in_proj = nn.Linear(d_model, 2 * d_inner, bias=False)
        self.conv1d = nn.Conv1d(d_inner, d_inner, d_conv, groups=d_inner, padding=d_conv - 1)
        self.x_proj = nn.Linear(d_inner, self.dt_rank + 2 * d_state, bias=False)
        self.dt_proj = nn.Linear(self.dt_rank, d_inner, bias=True)
        # khởi tạo Δ trong [1e-3, 1e-1] như bài báo gốc
        dt = torch.exp(torch.rand(d_inner) * (math.log(0.1) - math.log(1e-3)) + math.log(1e-3))
        with torch.no_grad():
            self.dt_proj.bias.copy_(dt + torch.log(-torch.expm1(-dt)))
        A = torch.arange(1, d_state + 1, dtype=torch.float32).repeat(d_inner, 1)
        self.A_log = nn.Parameter(torch.log(A))                 # A = -exp(A_log) < 0 -> ổn định
        self.D = nn.Parameter(torch.ones(d_inner))
        self.out_proj = nn.Linear(d_inner, d_model, bias=False)

    def selective_scan(self, u, delta, A, B, C):
        # u, delta: (N, L, Di); A: (Di, S); B, C: (N, L, S)
        N, L, Di = u.shape
        dA = torch.exp(delta.unsqueeze(-1) * A)                 # (N, L, Di, S)
        dBu = delta.unsqueeze(-1) * B.unsqueeze(2) * u.unsqueeze(-1)
        h = u.new_zeros(N, Di, self.d_state)
        ys = []
        for t in range(L):                                      # L = 16..64 khung -> vòng lặp rất nhẹ
            h = dA[:, t] * h + dBu[:, t]
            ys.append((h * C[:, t].unsqueeze(1)).sum(-1))
        return torch.stack(ys, 1) + u * self.D

    def forward(self, x):                                       # x: (N, L, d_model)
        L = x.shape[1]
        u, z = self.in_proj(x).chunk(2, dim=-1)
        u = F.silu(self.conv1d(u.transpose(1, 2))[..., :L].transpose(1, 2))
        dt, B, C = self.x_proj(u).split([self.dt_rank, self.d_state, self.d_state], dim=-1)
        delta = F.softplus(self.dt_proj(dt))
        A = -torch.exp(self.A_log)
        y = self.selective_scan(u, delta, A, B, C)
        return self.out_proj(y * F.silu(z))


def _make_mamba(d_model, d_state, use_official):
    if use_official:
        from mamba_ssm import Mamba  # cần CUDA + `pip install mamba-ssm`
        return Mamba(d_model=d_model, d_state=d_state, d_conv=4, expand=2)
    return MambaBlock(d_model, d_state=d_state)


class BiMambaLayer(nn.Module):
    """Mamba hai chiều (xuôi + ngược thời gian) + residual + RMSNorm."""

    def __init__(self, d_model, d_state=16, dropout=0.1, use_official=False):
        super().__init__()
        self.norm = RMSNorm(d_model)
        self.fwd = _make_mamba(d_model, d_state, use_official)
        self.bwd = _make_mamba(d_model, d_state, use_official)
        self.drop = nn.Dropout(dropout)

    def forward(self, x):
        h = self.norm(x)
        y = self.fwd(h) + self.bwd(h.flip(1)).flip(1)
        return x + self.drop(y)


# ---------------------------------------------------------------------------
# 4. Mô hình hoàn chỉnh Tầng 2
# ---------------------------------------------------------------------------
class SkeletonGCNMamba(nn.Module):
    def __init__(self, num_classes=6, in_c=3, gcn_channels=(64, 64, 128, 128), gcn_strides=(1, 1, 2, 1),
                 d_model=128, n_mamba=2, d_state=16, embed_dim=256, dropout=0.1, use_official_mamba=False):
        super().__init__()
        self.gcn = SkeletonGCN(in_c, gcn_channels, gcn_strides, dropout)
        Cg = self.gcn.out_channels
        # gộp khớp có trọng số chú ý (khớp quan trọng như hông, vai được ưu tiên tự động)
        self.joint_attn = nn.Conv2d(Cg, 1, 1)
        self.proj = nn.Linear(Cg, d_model)
        self.mamba = nn.ModuleList([BiMambaLayer(d_model, d_state, dropout, use_official_mamba) for _ in range(n_mamba)])
        self.norm = RMSNorm(d_model)
        self.embed = nn.Sequential(nn.Linear(2 * d_model, embed_dim), nn.GELU(), nn.Dropout(dropout))
        self.cls = nn.Linear(embed_dim, num_classes)

    def forward(self, x, return_embedding=False):
        """x: (N, C, T, V) hoặc (N, C, T, V, M) với M người (gộp lấy max để xét tương tác xô xát)."""
        multi = x.dim() == 5
        if multi:
            N, C, T, V, M = x.shape
            x = x.permute(0, 4, 1, 2, 3).reshape(N * M, C, T, V)
        f = self.gcn(x)                                         # (N', D, T', V)
        w = torch.softmax(self.joint_attn(f), dim=-1)           # (N', 1, T', V)
        seq = (f * w).sum(-1).transpose(1, 2)                   # (N', T', D)
        seq = self.proj(seq)
        for layer in self.mamba:
            seq = layer(seq)
        seq = self.norm(seq)
        pooled = torch.cat([seq.mean(1), seq.amax(1)], -1)      # (N', 2*d_model)
        emb = self.embed(pooled)
        if multi:
            emb = emb.view(N, M, -1).amax(1)
        logits = self.cls(emb)
        return (logits, emb) if return_embedding else logits


if __name__ == "__main__":
    m = SkeletonGCNMamba()
    x = torch.randn(2, 3, 48, 17)
    logits, emb = m(x, return_embedding=True)
    print("logits", tuple(logits.shape), "embedding", tuple(emb.shape))
    print("params: %.2fM" % (sum(p.numel() for p in m.parameters()) / 1e6))
