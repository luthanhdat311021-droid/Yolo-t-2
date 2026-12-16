"""
Đánh giá checkpoint trên các tập val và (tùy chọn) hiệu chỉnh α, ngưỡng XAI trên dữ liệu thật.

  python evaluate.py --ckpts ckpt/school.pt ckpt/finetune.pt --data data/public data/school
  python evaluate.py --ckpts ckpt/finetune.pt --data data/public data/school --calib-out ckpt/xai_calibration_real.json
macro-F1 chỉ tính trên các lớp CÓ MẶT trong tập val (lớp chưa có dữ liệu không kéo điểm xuống).
"""
import argparse
import json

import numpy as np
import torch
from torch.utils.data import DataLoader

from benchmark import binary_f1, features_of
from data import ABNORMAL, CLASSES, SkeletonDataset
from models import build_model
from train import confusion, predict
from xai_rules import calibrate, rule_check


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpts", nargs="+", required=True)
    ap.add_argument("--data", nargs="+", required=True)
    ap.add_argument("--calib-out", help="hiệu chỉnh bằng checkpoint đầu tiên, gộp mọi tập val")
    a = ap.parse_args()
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    for i, c in enumerate(a.ckpts):
        ck = torch.load(c, map_location=dev)
        m = build_model(ck.get("arch", "gcn_mamba"), len(CLASSES)).to(dev)
        m.load_state_dict(ck["model"])
        m.class_mask = torch.tensor(ck.get("absent", [False] * len(CLASSES)), device=dev)
        dl, xai, yab = [], [], []
        for d in a.data:
            va = SkeletonDataset(f"{d}/val", train=False)
            P, Y = predict(m, DataLoader(va, 32), dev)
            cm = confusion(Y, P.argmax(1), len(CLASSES))
            tp, pres = np.diag(cm), cm.sum(1) > 0
            f1 = 2 * tp / np.maximum(cm.sum(0) + cm.sum(1), 1)
            p_dl, y_ab = P[:, ABNORMAL].sum(1), np.isin(Y, ABNORMAL)
            print(f"\n{c} | {d} | n={len(Y)} | acc {tp.sum() / cm.sum():.3f} | macro-F1 (lớp có mặt) {f1[pres].mean():.3f}"
                  f" | F1 bất thường/bình thường {binary_f1(p_dl >= .5, y_ab):.3f}")
            print("  F1 từng lớp:", {CLASSES[k]: round(float(f1[k]), 3) for k in np.where(pres)[0]})
            print(cm)
            k_ab = np.array(ABNORMAL)[P[:, ABNORMAL].argmax(1)]
            dl.append(p_dl); yab.append(y_ab)
            xai.append([rule_check(CLASSES[k], f)[0] for k, f in zip(k_ab, features_of(va))])
        if i == 0 and a.calib_out:
            cal = calibrate(np.concatenate(dl), np.concatenate(xai), np.concatenate(yab))
            json.dump(cal, open(a.calib_out, "w"), indent=1, default=float)
            print("\nHiệu chỉnh XAI:", cal, "->", a.calib_out)


if __name__ == "__main__":
    main()
