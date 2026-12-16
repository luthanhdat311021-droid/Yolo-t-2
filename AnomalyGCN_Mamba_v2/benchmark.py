"""
Chương 4 - So sánh và ablation trên CÙNG dữ liệu, CÙNG cấu hình huấn luyện:

  (1) Tầng 2: Skeleton GCN + Mamba  vs  ST-GCN, CTR-GCN, GCN+Transformer, GCN+TCN (bỏ Mamba)
      độ đo: Accuracy, macro-F1, ROC-AUC (bất thường/bình thường), số tham số, FLOPs, độ trễ suy luận.
  (2) Tầng 3: DL đơn thuần  vs  hệ luật đơn thuần  vs  DL + XAI (R = α·P_DL + β·P_XAI, α hiệu chỉnh trên val)
      + đối chứng RandomForest / SVM / XGBoost trên đặc trưng thủ công (nếu đã cài).

  python benchmark.py --synthetic --epochs 15
  python benchmark.py --data data/public --epochs 60
Kết quả: results/benchmark.md và results/benchmark.json
"""
import argparse
import json
import os
import time

import numpy as np
import torch
from torch.utils.data import DataLoader

from data import ABNORMAL, CLASSES
from models import MODELS, build_model
from train import confusion, fit, load_data, macro_f1, predict
from xai_rules import FEATURE_NAMES, TH, calibrate, handcrafted_features, rule_check, rules_only_predict


def roc_auc(score, y):
    """AUC = P(score_dương > score_âm), tính bằng hạng (không cần sklearn)."""
    order = np.argsort(score)
    ranks = np.empty(len(score)); ranks[order] = np.arange(1, len(score) + 1)
    pos = y.astype(bool); n1, n0 = pos.sum(), (~pos).sum()
    if n1 == 0 or n0 == 0:
        return float("nan")
    return float((ranks[pos].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def binary_f1(pred, y):
    tp = (pred & y).sum(); fp = (pred & ~y).sum(); fn = (~pred & y).sum()
    return 2 * tp / max(2 * tp + fp + fn, 1)


def cost(model, T=48, M=2, dev="cpu"):
    x = torch.randn(1, 3, T, 17, M, device=dev)
    params = sum(p.numel() for p in model.parameters())
    try:
        from thop import profile
        import copy
        flops = 2 * profile(copy.deepcopy(model), inputs=(x,), verbose=False)[0]   # MACs -> FLOPs
    except Exception:
        flops = float("nan")
    model.eval()
    with torch.no_grad():
        for _ in range(3):
            model(x)
        t0 = time.perf_counter()
        for _ in range(20):
            model(x)
    return params, flops, (time.perf_counter() - t0) / 20 * 1000


def features_of(ds, fps=15):
    F = []
    for x in ds.X:                                   # x: (3, T, V, M) -> người chính + người còn lại
        main, other = x[..., 0].transpose(1, 2, 0), x[..., 1].transpose(1, 2, 0) if x.shape[-1] > 1 else None
        F.append(handcrafted_features(main, fps, other=other))
    return F


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data")
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--n-synth", type=int, default=60)
    ap.add_argument("--epochs", type=int, default=15)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--bs", type=int, default=32)
    ap.add_argument("--models", nargs="+", default=MODELS)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    if not (a.synthetic or a.data):
        raise SystemExit("Cần --data hoặc --synthetic")
    os.makedirs(a.out, exist_ok=True); os.makedirs("ckpt", exist_ok=True)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    tr, va = load_data(a)
    y_abn = np.isin(va.y, ABNORMAL)
    print(f"train {len(tr)} | val {len(va)} | thiết bị {dev}")

    rows, probs_of = [], {}
    for name in a.models:
        torch.manual_seed(a.seed); np.random.seed(a.seed)
        print(f"\n=== {name} ===")
        m = build_model(name, len(CLASSES)).to(dev)
        fit(m, tr, va, a.epochs, a.lr, a.bs, dev, out=f"ckpt/{name}.pt", meta={"arch": name},
            log=lambda s: print(s) if s.strip().startswith("epoch") and int(s.split()[1]) % 5 == 0 else None)
        P, Y = predict(m, DataLoader(va, a.bs), dev)
        probs_of[name] = P
        cm = confusion(Y, P.argmax(1), len(CLASSES))
        params, flops, ms = cost(m, dev=dev)
        rows.append({"model": name, "acc": np.trace(cm) / cm.sum(), "macro_f1": macro_f1(cm),
                     "auc": roc_auc(P[:, ABNORMAL].sum(1), y_abn), "params_M": params / 1e6,
                     "GFLOPs": flops / 1e9, "ms": ms, "cm": cm.tolist()})
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in rows[-1].items() if k != "cm"})

    # ---------------- Tầng 3: XAI ----------------
    main_m = "gcn_mamba" if "gcn_mamba" in probs_of else a.models[0]
    P = probs_of[main_m]
    feats = features_of(va)
    p_dl = P[:, ABNORMAL].sum(1)
    k_ab = np.array(ABNORMAL)[P[:, ABNORMAL].argmax(1)]
    p_xai = np.array([rule_check(CLASSES[k], f, TH)[0] for k, f in zip(k_ab, feats)])
    cal = calibrate(p_dl, p_xai, y_abn)
    R = cal["alpha"] * p_dl + cal["beta"] * p_xai
    rules_pred = np.array([rules_only_predict(f) for f in feats])
    xai_rows = [
        {"method": f"Chỉ DL ({main_m}), ngưỡng 0.5", "f1": binary_f1(p_dl >= .5, y_abn), "auc": roc_auc(p_dl, y_abn)},
        {"method": "Chỉ hệ luật XAI", "f1": binary_f1(np.isin(rules_pred, ABNORMAL), y_abn), "auc": roc_auc(p_xai, y_abn)},
        {"method": f"DL + XAI (α={cal['alpha']}, β={cal['beta']}, ngưỡng={cal['thr']})",
         "f1": binary_f1(R >= cal["thr"], y_abn), "auc": roc_auc(R, y_abn)},
    ]
    # đối chứng học máy trên đặc trưng thủ công (đề cương: XGBoost / Random Forest / SVM)
    Ftr = np.array([[f[k] for k in FEATURE_NAMES] for f in features_of(tr)])
    Fva = np.array([[f[k] for k in FEATURE_NAMES] for f in feats])
    ytr = np.isin(tr.y, ABNORMAL)
    clfs = []
    try:
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.svm import SVC
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        clfs += [("Random Forest (đặc trưng thủ công)", RandomForestClassifier(200, random_state=0)),
                 ("SVM RBF (đặc trưng thủ công)", make_pipeline(StandardScaler(), SVC(probability=True)))]
    except ImportError:
        print("(chưa cài scikit-learn -> bỏ qua RF/SVM: pip install scikit-learn)")
    try:
        from xgboost import XGBClassifier
        clfs.append(("XGBoost (đặc trưng thủ công)", XGBClassifier(n_estimators=200, max_depth=4)))
    except ImportError:
        print("(chưa cài xgboost -> bỏ qua: pip install xgboost)")
    for nm, c in clfs:
        c.fit(Ftr, ytr)
        s = c.predict_proba(Fva)[:, 1]
        xai_rows.append({"method": nm, "f1": binary_f1(s >= .5, y_abn), "auc": roc_auc(s, y_abn)})

    # ---------------- báo cáo ----------------
    L = ["# Kết quả so sánh mô hình\n", f"Dữ liệu: {'tổng hợp (chỉ để kiểm tra pipeline)' if a.synthetic else a.data} | "
         f"train {len(tr)} / val {len(va)} (chia theo người) | {a.epochs} epoch | thiết bị {dev}\n",
         "## 1. Tầng 2 - Skeleton GCN + Mamba và các mô hình cơ sở\n",
         "| Mô hình | Accuracy | Macro-F1 | ROC-AUC | Tham số (M) | GFLOPs | Độ trễ (ms/mẫu) |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['model']} | {r['acc']:.3f} | {r['macro_f1']:.3f} | {r['auc']:.3f} | {r['params_M']:.2f} | "
                 f"{r['GFLOPs']:.3f} | {r['ms']:.1f} |")
    L += ["\n`gcn_tcn` = ablation bỏ khối Mamba; `gcn_transformer` = thay Mamba bằng Transformer.\n",
          "## 2. Tầng 3 - XAI (phát hiện bất thường nhị phân trên tập val)\n",
          "| Phương pháp | F1 | ROC-AUC |", "|---|---|---|"]
    L += [f"| {r['method']} | {r['f1']:.3f} | {r['auc']:.3f} |" for r in xai_rows]
    L += [f"\n## 3. Ma trận nhầm lẫn ({main_m})\n", "Hàng = thật, cột = dự đoán: " + ", ".join(CLASSES) + "\n", "```"]
    L += [" ".join(f"{v:4d}" for v in row) for row in next(r["cm"] for r in rows if r["model"] == main_m)]
    L += ["```"]
    open(os.path.join(a.out, "benchmark.md"), "w", encoding="utf-8").write("\n".join(L))
    json.dump({"tang2": rows, "tang3": xai_rows, "calibration": cal}, open(os.path.join(a.out, "benchmark.json"), "w",
              encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    json.dump(cal, open("ckpt/xai_calibration.json", "w"), indent=1)
    print("\n" + "\n".join(L))


if __name__ == "__main__":
    main()
