"""
Chạy thuật toán 3 tầng trên video quay sẵn (đúng phạm vi đề cương: đánh giá ngoại tuyến), webcam hoặc RTSP.

  Tầng 1: OpenCV đọc khung + YOLO26-pose (phát hiện người + 17 khớp) + ByteTrack (ID) + Kalman (trong data.py)
  Tầng 2: Skeleton GCN + Mamba (hoặc mô hình đối chứng, đọc từ checkpoint) -> xác suất hành vi
  Tầng 3: hệ luật XAI kiểm chứng chéo -> R = α·P_DL + β·P_XAI, mức Bình thường/Nghi ngờ/Bất thường + lý do

  python infer_video.py --source video.mp4 --ckpt ckpt/gcn_mamba.pt --save-video out.mp4
  python infer_video.py --source 0 --ckpt ckpt/gcn_mamba.pt --show
  Đối chứng tầng thị giác: --pose yolo11n-pose.pt

Đầu ra: results/<tên video>_events.csv (mỗi lần đánh giá một ID) - chỉ lưu khung xương/điểm số, không lưu video gốc
(trừ khi bật --save-video, ảnh xuất ra chỉ vẽ khung xương trên nền đen để bảo vệ quyền riêng tư nếu --skeleton-only).
"""
import argparse
import csv
import json
import os
import time
from collections import defaultdict, deque

import numpy as np
import torch

from data import CLASSES, to_model_input
from models import build_model
from xai_rules import RiskTracker, assess

COLORS = {0: (0, 200, 0), 1: (0, 200, 255), 2: (0, 0, 255)}
EDGES = [(5, 7), (7, 9), (6, 8), (8, 10), (5, 6), (5, 11), (6, 12), (11, 12), (11, 13), (13, 15), (12, 14), (14, 16),
         (0, 5), (0, 6)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True, help="video, số webcam hoặc rtsp://")
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--calib", default="ckpt/xai_calibration.json", help="α, ngưỡng từ benchmark.py")
    ap.add_argument("--pose", default="yolo26n-pose.pt")
    ap.add_argument("--T", type=int, default=48)
    ap.add_argument("--stride", type=int, default=8, help="chạy Tầng 2-3 mỗi N khung")
    ap.add_argument("--fps", type=int, default=15)
    ap.add_argument("--k", type=int, default=3, help="số cửa sổ liên tiếp mức cao để kết luận bất thường")
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--save-video")
    ap.add_argument("--skeleton-only", action="store_true", help="video xuất ra chỉ có khung xương (ẩn danh)")
    ap.add_argument("--max-frames", type=int, default=0)
    a = ap.parse_args()

    import cv2
    from ultralytics import YOLO
    src = int(a.source) if a.source.isdigit() else a.source
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    ck = torch.load(a.ckpt, map_location=dev)
    model = build_model(ck.get("arch", "gcn_mamba"), len(CLASSES)).to(dev).eval()
    model.load_state_dict(ck["model"])
    absent = torch.tensor(ck.get("absent", [False] * len(CLASSES)), device=dev)
    cal = json.load(open(a.calib)) if os.path.exists(a.calib) else {"alpha": 0.6, "thr": 0.65}
    thr = (min(0.4, cal["thr"] - 0.1), cal["thr"])
    print(f"Mô hình {ck.get('arch', 'gcn_mamba')} | α={cal['alpha']} β={1 - cal['alpha']:.2f} | ngưỡng {thr}")

    pose = YOLO(a.pose)
    buf = defaultdict(lambda: deque(maxlen=a.T))
    trackers = defaultdict(lambda: RiskTracker(a.k))
    label = {}
    os.makedirs("results", exist_ok=True)
    base = "webcam" if isinstance(src, int) else os.path.splitext(os.path.basename(str(src)))[0]
    fcsv = open(f"results/{base}_events.csv", "w", newline="", encoding="utf-8")
    wr = csv.writer(fcsv)
    wr.writerow(["khung", "id", "lop_dl", "lop_nghi_ngo", "P_DL", "P_XAI", "R", "muc", "ket_luan_bat_thuong", "giai_thich"])
    writer, t0, i = None, time.time(), 0

    for r in pose.track(src, stream=True, tracker="bytetrack.yaml", persist=True, classes=[0], verbose=False):
        i += 1
        if a.max_frames and i > a.max_frames:
            break
        ids = r.boxes.id.int().tolist() if (r.boxes is not None and r.boxes.id is not None) else []
        kps = r.keypoints.data.cpu().numpy() if (ids and r.keypoints is not None) else []
        boxes = r.boxes.xyxy.cpu().numpy() if ids else []
        for tid, kp in zip(ids, kps):
            buf[tid].append(kp)
        if ids and i % a.stride == 0:
            hips = {tid: kp[[11, 12], :2].mean(0) for tid, kp in zip(ids, kps)}
            for tid in ids:
                seq = np.array(buf[tid])
                if len(seq) < a.T // 2:
                    continue
                others = [o for o in ids if o != tid and len(buf[o]) >= len(seq)]
                near = min(others, key=lambda o: np.linalg.norm(hips[o] - hips[tid]), default=None)
                tracks = [seq] + ([np.array(buf[near])[-len(seq):]] if near is not None else [])
                x = to_model_input(tracks, a.T)
                if x.shape[-1] < 2:
                    x = np.concatenate([x, np.zeros_like(x)], -1)
                with torch.no_grad():
                    probs = torch.softmax(model(torch.from_numpy(x).unsqueeze(0).to(dev)).masked_fill(absent, -1e4), 1)[0].cpu().numpy()
                res = assess(probs, seq, other=tracks[1] if len(tracks) > 1 else None,
                             alpha=cal["alpha"], thr=thr, fps=a.fps)
                new_alarm = trackers[tid].update(res["muc_id"])
                label[tid] = (res["muc_id"], f"ID{tid} {res['muc']} {res['lop_nghi_ngo'] if res['muc_id'] else ''} R={res['R']}")
                wr.writerow([i, tid, res["lop_dl"], res["lop_nghi_ngo"], res["P_DL"], res["P_XAI"], res["R"], res["muc"],
                             int(trackers[tid].active), " | ".join(res["giai_thich"])])
                if new_alarm:
                    print(f"[khung {i}] ID {tid}: BẤT THƯỜNG - {res['lop_nghi_ngo']} | R={res['R']} "
                          f"(DL={res['P_DL']}, XAI={res['P_XAI']}) | lý do: {'; '.join(res['giai_thich'])}", flush=True)
        if a.show or a.save_video:
            img = np.zeros_like(r.orig_img) if a.skeleton_only else r.orig_img.copy()
            for tid, kp, b in zip(ids, kps, boxes):
                lvl, txt = label.get(tid, (0, f"ID{tid}"))
                c = COLORS[lvl]
                for p, q in EDGES:
                    if kp[p, 2] > .3 and kp[q, 2] > .3:
                        cv2.line(img, tuple(map(int, kp[p, :2])), tuple(map(int, kp[q, :2])), c, 2)
                cv2.rectangle(img, tuple(map(int, b[:2])), tuple(map(int, b[2:])), c, 2)
                cv2.putText(img, txt, (int(b[0]), int(b[1]) - 6), cv2.FONT_HERSHEY_SIMPLEX, .55, c, 2)
            if a.save_video:
                if writer is None:
                    writer = cv2.VideoWriter(a.save_video, cv2.VideoWriter_fourcc(*"mp4v"), a.fps, img.shape[1::-1])
                writer.write(img)
            if a.show:
                cv2.imshow("GCN-Mamba + XAI", img)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    fcsv.close()
    if writer:
        writer.release()
    print(f"Xong {i} khung, {i / (time.time() - t0):.1f} khung/giây -> results/{base}_events.csv")


if __name__ == "__main__":
    main()
