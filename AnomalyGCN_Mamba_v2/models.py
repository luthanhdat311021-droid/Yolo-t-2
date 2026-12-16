"""
Tầng 2 - Mô hình đề xuất và các mô hình đối chứng (cùng giao diện vào/ra để so sánh công bằng).

    gcn_mamba        Skeleton GCN + Mamba hai chiều       (mô hình ĐỀ XUẤT - model.py)
    stgcn            ST-GCN  [Yan 2018]: đồ thị CỐ ĐỊNH + tích chập thời gian
    ctrgcn           CTR-GCN (rút gọn): đồ thị THÍCH NGHI theo kênh + tích chập thời gian đa tỉ lệ
    gcn_transformer  Skeleton GCN + Transformer Encoder   (thay Mamba bằng self-attention O(T^2))
    gcn_tcn          Ablation: Skeleton GCN + tích chập thời gian (bỏ khối Mamba)

Đầu vào: (N, C, T, V) hoặc (N, C, T, V, M).  Đầu ra: logits (N, num_classes) [, embedding].
"""
import torch
import torch.nn as nn
import torch.nn.functional as F

from model import (NUM_JOINTS, RMSNorm, SkeletonGCN, SkeletonGCNMamba, TemporalConv,
                   build_adjacency)


class _Head(nn.Module):
    """Phần chung: gộp nhiều người (max) + embedding + phân lớp."""

    def __init__(self, d, num_classes, embed_dim=256, dropout=0.1):
        super().__init__()
        self.embed = nn.Sequential(nn.Linear(d, embed_dim), nn.GELU(), nn.Dropout(dropout))
        self.cls = nn.Linear(embed_dim, num_classes)


def _split_persons(x):
    if x.dim() == 5:
        N, C, T, V, M = x.shape
        return x.permute(0, 4, 1, 2, 3).reshape(N * M, C, T, V), N, M
    return x, x.shape[0], 1


# ---------------------------------------------------------------------------- ST-GCN
class FixedGraphConv(nn.Module):
    def __init__(self, in_c, out_c, A):
        super().__init__()
        self.register_buffer("A", A)
        self.edge_imp = nn.Parameter(torch.ones_like(A))          # "edge importance weighting" của ST-GCN
        self.conv = nn.Conv2d(in_c, out_c * A.shape[0], 1)
        self.K, self.out_c = A.shape[0], out_c
        self.bn = nn.BatchNorm2d(out_c)

    def forward(self, x):
        N, _, T, V = x.shape
        y = self.conv(x).view(N, self.K, self.out_c, T, V)
        y = torch.einsum("nkctv,kvw->nctw", y, self.A * self.edge_imp)
        return F.relu(self.bn(y))


class STGCN(nn.Module):
    def __init__(self, num_classes, in_c=3, channels=(64, 64, 128, 128, 256), strides=(1, 1, 2, 1, 2), dropout=0.1):
        super().__init__()
        A = build_adjacency()
        self.data_bn = nn.BatchNorm1d(in_c * NUM_JOINTS)
        self.gcn, self.tcn, self.res = nn.ModuleList(), nn.ModuleList(), nn.ModuleList()
        c = in_c
        for i, (oc, s) in enumerate(zip(channels, strides)):
            self.gcn.append(FixedGraphConv(c, oc, A))
            self.tcn.append(TemporalConv(oc, stride=s, dropout=dropout))
            self.res.append(nn.Identity() if (c == oc and s == 1) else
                            nn.Sequential(nn.Conv2d(c, oc, 1, (s, 1)), nn.BatchNorm2d(oc)) if i else _Zero())
            c = oc
        self.head = _Head(c, num_classes, dropout=dropout)

    def forward(self, x, return_embedding=False):
        x, N, M = _split_persons(x)
        n, C, T, V = x.shape
        x = self.data_bn(x.permute(0, 1, 3, 2).reshape(n, C * V, T)).reshape(n, C, V, T).permute(0, 1, 3, 2)
        for g, t, r in zip(self.gcn, self.tcn, self.res):
            x = F.relu(t(g(x)) + r(x))
        emb = self.head.embed(x.mean((2, 3))).view(N, M, -1).amax(1)
        logits = self.head.cls(emb)
        return (logits, emb) if return_embedding else logits


class _Zero(nn.Module):
    def forward(self, x):
        return 0


# ---------------------------------------------------------------------------- CTR-GCN (rút gọn)
class CTRGC(nn.Module):
    """Channel-wise Topology Refinement: mỗi kênh có đồ thị riêng = A + α·tanh(φ(x_i) - ψ(x_j))."""

    def __init__(self, in_c, out_c, A, rel=8):
        super().__init__()
        self.register_buffer("A", A)
        self.K = A.shape[0]
        r = max(in_c // rel, 8)
        self.conv1 = nn.ModuleList([nn.Conv2d(in_c, r, 1) for _ in range(self.K)])
        self.conv2 = nn.ModuleList([nn.Conv2d(in_c, r, 1) for _ in range(self.K)])
        self.conv3 = nn.ModuleList([nn.Conv2d(in_c, out_c, 1) for _ in range(self.K)])
        self.conv4 = nn.ModuleList([nn.Conv2d(r, out_c, 1) for _ in range(self.K)])
        self.alpha = nn.Parameter(torch.zeros(1))
        self.bn = nn.BatchNorm2d(out_c)
        self.down = nn.Identity() if in_c == out_c else nn.Sequential(nn.Conv2d(in_c, out_c, 1), nn.BatchNorm2d(out_c))

    def forward(self, x):
        out = 0
        for k in range(self.K):
            q, p = self.conv1[k](x).mean(2), self.conv2[k](x).mean(2)          # (N, r, V)
            rel = self.conv4[k](torch.tanh(q.unsqueeze(-1) - p.unsqueeze(-2)))  # (N, C, V, V) theo kênh
            Ak = self.A[k].view(1, 1, *self.A[k].shape) + self.alpha * rel
            out = out + torch.einsum("nctv,ncvw->nctw", self.conv3[k](x), Ak)
        return F.relu(self.bn(out) + self.down(x))


class MultiScaleTCN(nn.Module):
    def __init__(self, c, stride=1, dropout=0.1):
        super().__init__()
        b = c // 4
        self.branches = nn.ModuleList([
            nn.Sequential(nn.Conv2d(c, b, 1), nn.BatchNorm2d(b), nn.ReLU(),
                          nn.Conv2d(b, b, (5, 1), (stride, 1), (2 * d, 0), (d, 1)), nn.BatchNorm2d(b))
            for d in (1, 2)])
        self.pool = nn.Sequential(nn.Conv2d(c, b, 1), nn.BatchNorm2d(b), nn.ReLU(),
                                  nn.MaxPool2d((3, 1), (stride, 1), (1, 0)), nn.BatchNorm2d(b))
        self.point = nn.Sequential(nn.Conv2d(c, c - 3 * b, 1, (stride, 1)), nn.BatchNorm2d(c - 3 * b))
        self.drop = nn.Dropout(dropout)

    def forward(self, x):
        return self.drop(torch.cat([br(x) for br in self.branches] + [self.pool(x), self.point(x)], 1))


class CTRGCN(nn.Module):
    def __init__(self, num_classes, in_c=3, channels=(64, 64, 128, 128, 256), strides=(1, 1, 2, 1, 2), dropout=0.1):
        super().__init__()
        A = build_adjacency()
        self.data_bn = nn.BatchNorm1d(in_c * NUM_JOINTS)
        self.gcn, self.tcn, self.res = nn.ModuleList(), nn.ModuleList(), nn.ModuleList()
        c = in_c
        for i, (oc, s) in enumerate(zip(channels, strides)):
            self.gcn.append(CTRGC(c, oc, A))
            self.tcn.append(MultiScaleTCN(oc, s, dropout))
            self.res.append(nn.Identity() if (c == oc and s == 1) else
                            nn.Sequential(nn.Conv2d(c, oc, 1, (s, 1)), nn.BatchNorm2d(oc)) if i else _Zero())
            c = oc
        self.head = _Head(c, num_classes, dropout=dropout)

    forward = STGCN.forward


# ---------------------------------------------------------------------------- GCN + mô hình thời gian
class _GCNTemporal(nn.Module):
    """Skeleton GCN dùng chung với mô hình đề xuất, chỉ thay khối mô hình hóa thời gian."""

    def __init__(self, num_classes, temporal, d_model=128, dropout=0.1):
        super().__init__()
        self.gcn = SkeletonGCN(dropout=dropout)
        Cg = self.gcn.out_channels
        self.joint_attn = nn.Conv2d(Cg, 1, 1)
        self.proj = nn.Linear(Cg, d_model)
        self.temporal = temporal
        self.norm = RMSNorm(d_model)
        self.head = _Head(2 * d_model, num_classes, dropout=dropout)

    def forward(self, x, return_embedding=False):
        x, N, M = _split_persons(x)
        f = self.gcn(x)
        w = torch.softmax(self.joint_attn(f), dim=-1)
        seq = self.proj((f * w).sum(-1).transpose(1, 2))         # (N', T', D)
        seq = self.norm(self.temporal(seq))
        emb = self.head.embed(torch.cat([seq.mean(1), seq.amax(1)], -1)).view(N, M, -1).amax(1)
        logits = self.head.cls(emb)
        return (logits, emb) if return_embedding else logits


class TransformerTemporal(nn.Module):
    def __init__(self, d, n_layers=2, n_heads=4, max_len=256, dropout=0.1):
        super().__init__()
        self.pos = nn.Parameter(torch.zeros(1, max_len, d))
        layer = nn.TransformerEncoderLayer(d, n_heads, 2 * d, dropout, batch_first=True, norm_first=True)
        self.enc = nn.TransformerEncoder(layer, n_layers, enable_nested_tensor=False)

    def forward(self, x):
        return self.enc(x + self.pos[:, :x.shape[1]])


class TCNTemporal(nn.Module):
    """Ablation: thay Mamba bằng 2 lớp tích chập thời gian 1D có residual (cùng số lớp)."""

    def __init__(self, d, n_layers=2, kernel=9, dropout=0.1):
        super().__init__()
        self.layers = nn.ModuleList([nn.Sequential(nn.Conv1d(d, d, kernel, padding=kernel // 2), nn.BatchNorm1d(d),
                                                   nn.GELU(), nn.Dropout(dropout)) for _ in range(n_layers)])

    def forward(self, x):
        x = x.transpose(1, 2)
        for l in self.layers:
            x = x + l(x)
        return x.transpose(1, 2)


# ---------------------------------------------------------------------------- nhà máy mô hình
MODELS = ["gcn_mamba", "stgcn", "ctrgcn", "gcn_transformer", "gcn_tcn"]


def build_model(name, num_classes, use_official_mamba=False):
    if name == "gcn_mamba":
        return SkeletonGCNMamba(num_classes=num_classes, use_official_mamba=use_official_mamba)
    if name == "stgcn":
        return STGCN(num_classes)
    if name == "ctrgcn":
        return CTRGCN(num_classes)
    if name == "gcn_transformer":
        return _GCNTemporal(num_classes, TransformerTemporal(128))
    if name == "gcn_tcn":
        return _GCNTemporal(num_classes, TCNTemporal(128))
    raise ValueError(f"mô hình '{name}' không có, chọn trong {MODELS}")


if __name__ == "__main__":
    x = torch.randn(2, 3, 48, 17, 2)
    for n in MODELS:
        m = build_model(n, 5).eval()
        lg, emb = m(x, return_embedding=True)
        print(f"{n:16s} logits {tuple(lg.shape)} emb {tuple(emb.shape)} params {sum(p.numel() for p in m.parameters()) / 1e6:.2f}M")
