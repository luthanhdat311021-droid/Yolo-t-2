"""
Huấn luyện Skeleton GCN + Mamba.

Học chuyển giao (Transfer Learning / Domain Adaptation) đúng như đề cương:
  B1 pre-train trên dữ liệu công khai:   python train.py --data data/public  --out ckpt/pretrain.pt
  B2 fine-tune trên dữ liệu tự quay:     python train.py --data data/school  --init ckpt/pretrain.pt --freeze-gcn 5 --lr 3e-4 --out ckpt/finetune.pt
Chạy thử với dữ liệu tổng hợp:          python train.py --synthetic --epochs 5
"""
import argparse
import os
import time

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader

from data import CLASSES, SkeletonDataset, make_synthetic
from model import SkeletonGCNMamba


def macro_f1(cm):
    tp = np.diag(cm)
    p = tp / np.maximum(cm.sum(0), 1)
    r = tp / np.maximum(cm.sum(1), 1)
    return float(np.mean(2 * p * r / np.maximum(p + r, 1e-9)))


@torch.no_grad()
def evaluate(model, loader, dev, n_cls):
    model.eval()
    cm = np.zeros((n_cls, n_cls), int)
    for x, y in loader:
        pred = model(x.to(dev)).argmax(1).cpu().numpy()
        for t, p in zip(y.numpy(), pred):
            cm[t, p] += 1
    return np.trace(cm) / cm.sum(), macro_f1(cm), cm


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", help="thư mục có train/ và val/ (mỗi thư mục chứa X.npy, y.npy)")
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--epochs", type=int, default=50)
    ap.add_argument("--bs", type=int, default=32)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--init", help="checkpoint pre-train để fine-tune")
    ap.add_argument("--freeze-gcn", type=int, default=0, help="số epoch đầu đóng băng Skeleton GCN khi fine-tune")
    ap.add_argument("--official-mamba", action="store_true", help="dùng kernel mamba-ssm (CUDA)")
    ap.add_argument("--out", default="ckpt/best.pt")
    a = ap.parse_args()

    dev = "cuda" if torch.cuda.is_available() else "cpu"
    if a.synthetic:
        X, y = make_synthetic(60)
        idx = np.random.default_rng(0).permutation(len(y)); cut = int(.8 * len(y))
        tr = SkeletonDataset(X=X[idx[:cut]], y=y[idx[:cut]], train=True)
        va = SkeletonDataset(X=X[idx[cut:]], y=y[idx[cut:]], train=False)
    else:
        tr = SkeletonDataset(os.path.join(a.data, "train"), train=True)
        va = SkeletonDataset(os.path.join(a.data, "val"), train=False)
    n_cls = len(CLASSES)
    tl = DataLoader(tr, a.bs, shuffle=True, drop_last=len(tr) > a.bs)
    vl = DataLoader(va, a.bs)

    model = SkeletonGCNMamba(num_classes=n_cls, use_official_mamba=a.official_mamba).to(dev)
    if a.init:
        sd = torch.load(a.init, map_location=dev)["model"]
        sd = {k: v for k, v in sd.items() if not k.startswith("cls.")}  # bỏ đầu phân lớp nếu số lớp khác
        print("nạp pre-train:", model.load_state_dict(sd, strict=False))

    # trọng số lớp chống mất cân bằng dữ liệu
    cnt = np.bincount(tr.y, minlength=n_cls).astype(float)
    w = torch.tensor(cnt.sum() / np.maximum(cnt, 1) / n_cls, dtype=torch.float32, device=dev)
    crit = nn.CrossEntropyLoss(weight=w, label_smoothing=0.1)
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=1e-2)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, a.lr, total_steps=a.epochs * max(len(tl), 1))

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    best = -1
    for ep in range(1, a.epochs + 1):
        freeze = ep <= a.freeze_gcn
        for p in model.gcn.parameters():
            p.requires_grad = not freeze
        model.train(); t0, tot, n = time.time(), 0.0, 0
        for x, y in tl:
            x, y = x.to(dev), y.to(dev)
            loss = crit(model(x), y)
            opt.zero_grad(); loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step(); sched.step()
            tot += loss.item() * len(y); n += len(y)
        acc, f1, cm = evaluate(model, vl, dev, n_cls)
        print(f"epoch {ep:3d} | loss {tot / n:.4f} | val acc {acc:.3f} | macro-F1 {f1:.3f} | {time.time() - t0:.1f}s"
              + (" | GCN đóng băng" if freeze else ""))
        if f1 > best:
            best = f1
            torch.save({"model": model.state_dict(), "classes": CLASSES, "f1": f1}, a.out)
    print("macro-F1 tốt nhất:", round(best, 3), "->", a.out)
    print("ma trận nhầm lẫn (hàng=thật, cột=dự đoán):\n", cm)


if __name__ == "__main__":
    main()
