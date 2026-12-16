"""
Huấn luyện một mô hình Tầng 2 (đề xuất hoặc đối chứng).

  Chạy thử dữ liệu tổng hợp:   python train.py --synthetic --model gcn_mamba --epochs 10
  B1 pre-train dữ liệu công khai (NTU, UR Fall, Le2i):
      python train.py --data data/public --model gcn_mamba --out ckpt/pretrain.pt
  B2 fine-tune video tự quay tại trường (học chuyển giao / thích nghi miền):
      python train.py --data data/school --model gcn_mamba --init ckpt/pretrain.pt --freeze-gcn 5 --lr 3e-4 --out ckpt/finetune.pt

  Thư mục --data gồm train/ và val/ (mỗi thư mục: X.npy, y.npy), đã chia THEO NGƯỜI bằng convert_datasets.py split.
"""
import argparse
import os
import time

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader

from data import CLASSES, SkeletonDataset, make_synthetic, split_by_group
from models import MODELS, build_model


def macro_f1(cm):
    tp = np.diag(cm)
    p, r = tp / np.maximum(cm.sum(0), 1), tp / np.maximum(cm.sum(1), 1)
    return float(np.mean(2 * p * r / np.maximum(p + r, 1e-9)))


@torch.no_grad()
def predict(model, loader, dev):
    model.eval()
    P, Y = [], []
    mask = getattr(model, "class_mask", None)
    for x, y in loader:
        lg = model(x.to(dev))
        if mask is not None:
            lg = lg.masked_fill(mask.to(lg.device), -1e4)
        P.append(torch.softmax(lg, 1).cpu().numpy()); Y.append(y.numpy())
    return np.concatenate(P), np.concatenate(Y)


def confusion(y, pred, n):
    cm = np.zeros((n, n), int)
    np.add.at(cm, (y, pred), 1)
    return cm


def load_data(a):
    if a.synthetic:
        X, y, g = make_synthetic(a.n_synth, seed=a.seed)
        tr_i, va_i = split_by_group(g, seed=a.seed)
        return (SkeletonDataset(X=X[tr_i], y=y[tr_i], train=True, seed=a.seed),
                SkeletonDataset(X=X[va_i], y=y[va_i], train=False))
    return (SkeletonDataset(os.path.join(a.data, "train"), train=True, seed=a.seed),
            SkeletonDataset(os.path.join(a.data, "val"), train=False))


def fit(model, tr, va, epochs=30, lr=1e-3, bs=32, dev="cpu", freeze_gcn=0, out=None, log=print, meta=None):
    n_cls = len(CLASSES)
    tl = DataLoader(tr, bs, shuffle=True, drop_last=len(tr) > bs)
    vl = DataLoader(va, bs)
    cnt = np.bincount(tr.y, minlength=n_cls).astype(float)              # trọng số lớp chống mất cân bằng
    w = torch.tensor(cnt.sum() / np.maximum(cnt, 1) / n_cls, dtype=torch.float32, device=dev)
    # lớp chưa có mẫu huấn luyện (vd. chưa quay xô xát) -> chặn logit để mô hình không bao giờ đoán lớp đó
    absent = torch.tensor(cnt == 0, device=dev)
    if hasattr(model, "class_mask"):
        model.class_mask = absent
    base_crit = nn.CrossEntropyLoss(weight=w, label_smoothing=0.0 if bool(absent.any()) else 0.1)  # smoothing chia xác suất cho lớp bị chặn -> tắt
    crit = lambda logits, y: base_crit(logits.masked_fill(absent, -1e4), y)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-2)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, lr, total_steps=epochs * max(len(tl), 1))
    best, best_state = -1, None
    gcn = getattr(model, "gcn", None)
    for ep in range(1, epochs + 1):
        if isinstance(gcn, nn.Module):
            for p in gcn.parameters():
                p.requires_grad = ep > freeze_gcn
        model.train(); t0, tot, n = time.time(), 0.0, 0
        for x, y in tl:
            x, y = x.to(dev), y.to(dev)
            loss = crit(model(x), y)
            opt.zero_grad(); loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step(); sched.step()
            tot += loss.item() * len(y); n += len(y)
        P, Y = predict(model, vl, dev)
        cm = confusion(Y, P.argmax(1), n_cls)
        acc, f1 = np.trace(cm) / cm.sum(), macro_f1(cm)
        log(f"  epoch {ep:3d} | loss {tot / n:.4f} | val acc {acc:.3f} | macro-F1 {f1:.3f} | {time.time() - t0:.1f}s")
        if f1 > best:
            best = f1
            best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
            if out:
                torch.save({"model": best_state, "classes": CLASSES, "f1": f1, "absent": (cnt == 0).tolist(), **(meta or {})}, out)
    model.load_state_dict(best_state)
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="gcn_mamba", choices=MODELS)
    ap.add_argument("--data")
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--n-synth", type=int, default=60, help="số mẫu tổng hợp mỗi lớp")
    ap.add_argument("--epochs", type=int, default=50)
    ap.add_argument("--bs", type=int, default=32)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--init", help="checkpoint pre-train để fine-tune")
    ap.add_argument("--freeze-gcn", type=int, default=0)
    ap.add_argument("--official-mamba", action="store_true")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out")
    a = ap.parse_args()
    if not (a.synthetic or a.data):
        raise SystemExit("Cần --data hoặc --synthetic")
    torch.manual_seed(a.seed); np.random.seed(a.seed)
    a.out = a.out or f"ckpt/{a.model}.pt"
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)

    dev = "cuda" if torch.cuda.is_available() else "cpu"
    tr, va = load_data(a)
    print(f"Mô hình {a.model} | train {len(tr)} | val {len(va)} | thiết bị {dev}")
    model = build_model(a.model, len(CLASSES), a.official_mamba).to(dev)
    model.class_mask = None
    if a.init:
        sd = torch.load(a.init, map_location=dev)["model"]
        cur = model.state_dict()                              # chỉ bỏ tham số khác kích thước (vd. đổi số lớp)
        sd = {k: v for k, v in sd.items() if k in cur and cur[k].shape == v.shape}
        print("nạp pre-train:", model.load_state_dict(sd, strict=False))
    best = fit(model, tr, va, a.epochs, a.lr, a.bs, dev, a.freeze_gcn, a.out, meta={"arch": a.model})
    P, Y = predict(model, DataLoader(va, a.bs), dev)
    print("macro-F1 tốt nhất:", round(best, 3), "->", a.out)
    print("ma trận nhầm lẫn (hàng=thật, cột=dự đoán):", CLASSES)
    print(confusion(Y, P.argmax(1), len(CLASSES)))


if __name__ == "__main__":
    main()
