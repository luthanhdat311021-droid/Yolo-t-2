"""
Ứng dụng DEMO trình diễn thuật toán 3 tầng (YOLO26-pose → Skeleton GCN + Mamba → XAI) trên trình duyệt.

  python demo_app.py --ckpt ckpt/gcn_mamba.pt          rồi mở http://127.0.0.1:8000

Chức năng: tải video lên / mở webcam / nhập URL RTSP; xem khung hình có khung xương tô màu theo mức rủi ro
(xanh = Bình thường, vàng = Nghi ngờ, đỏ = Bất thường); danh sách sự kiện kèm lý do do hệ luật XAI sinh ra;
chế độ "chỉ khung xương" để ẩn danh người trong hình.
"""
import argparse
import json
import os
import threading
import time
from collections import defaultdict, deque

import cv2
import numpy as np
import torch
import uvicorn
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse

from data import CLASSES, to_model_input
from models import build_model
from xai_rules import RiskTracker, assess

COLORS = {0: (60, 180, 60), 1: (0, 200, 255), 2: (40, 40, 230)}
EDGES = [(5, 7), (7, 9), (6, 8), (8, 10), (5, 6), (5, 11), (6, 12), (11, 12), (11, 13), (13, 15), (12, 14), (14, 16),
         (0, 5), (0, 6)]
VN = {"binh_thuong": "Bình thường", "gan_giong_bat_thuong": "Gần giống bất thường", "te_nga": "Té ngã",
      "bat_dong_keo_dai": "Bất động kéo dài", "xo_xat": "Xô xát"}
UPLOAD_DIR = "uploads"


class Pipeline:
    def __init__(self, ckpt, calib, pose_w, T=48, stride=8, fps=15, k=3):
        from ultralytics import YOLO
        self.dev = "cuda" if torch.cuda.is_available() else "cpu"
        ck = torch.load(ckpt, map_location=self.dev)
        self.arch = ck.get("arch", "gcn_mamba")
        self.model = build_model(self.arch, len(CLASSES)).to(self.dev).eval()
        self.model.load_state_dict(ck["model"])
        self.absent = torch.tensor(ck.get("absent", [False] * len(CLASSES)), device=self.dev)
        self.cal = json.load(open(calib)) if os.path.exists(calib) else {"alpha": 0.6, "thr": 0.65}
        self.thr = (min(0.4, self.cal["thr"] - 0.1), self.cal["thr"])
        self.pose_w, self.T, self.stride, self.fps, self.k = pose_w, T, stride, fps, k
        self.YOLO = YOLO
        self.lock = threading.Lock()
        self.jpeg, self.events, self.running, self.thread = None, deque(maxlen=200), False, None
        self.status = {"dang_chay": False, "nguon": None, "khung": 0, "fps": 0.0, "so_nguoi": 0, "loi": None}
        self.skeleton_only = False
        self.last_src = 0
        self.session = 0                                     # mỗi lần Bắt đầu/Dừng tăng 1 -> phiên cũ tự thoát
        self.ctl = threading.Lock()

    # ------------------------------------------------------------------ điều khiển
    def start(self, src, skeleton_only=False):
        with self.ctl:
            self._halt()
            self.last_src = src
            self.skeleton_only = skeleton_only
            self.events.clear()
            self.running = True
            self.thread = threading.Thread(target=self._run, args=(src, self.session), daemon=True)
            self.thread.start()

    def stop(self):
        with self.ctl:
            self._halt()
            self.status.update(dang_chay=False)

    def _halt(self):
        self.session += 1                                    # phiên cũ dù đang kẹt lúc mở webcam cũng không ghi đè được nữa
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        self.thread = None

    # ------------------------------------------------------------------ vòng xử lý
    def _run(self, src, sid):
        name = "webcam" if isinstance(src, int) else (str(src).split("@")[-1] if "://" in str(src) else os.path.basename(str(src)))
        self.status.update(dang_chay=True, nguon=name, khung=0, fps=0.0, loi=None)
        pose = self.YOLO(self.pose_w)                         # mô hình mới mỗi phiên -> reset ByteTrack
        buf = defaultdict(lambda: deque(maxlen=self.T))
        trackers = defaultdict(lambda: RiskTracker(self.k))
        label = {}
        t0, i, j, t_next = time.time(), 0, 0, 0.0
        live, src_fps = isinstance(src, int) or "://" in str(src), 30.0
        if not live:
            c = cv2.VideoCapture(src); src_fps = c.get(cv2.CAP_PROP_FPS) or 30.0; c.release()
        try:
            for r in pose.track(src, stream=True, tracker="bytetrack.yaml", persist=True, classes=[0], verbose=False):
                if sid != self.session:
                    break
                i += 1
                ids = r.boxes.id.int().tolist() if (r.boxes is not None and r.boxes.id is not None) else []
                kps = r.keypoints.data.cpu().numpy() if ids else []
                boxes = r.boxes.xyxy.cpu().numpy() if ids else []
                # mô hình học ở 15 khung/giây -> chỉ đưa vào bộ đệm đúng nhịp đó dù camera/GPU chạy nhanh hơn
                t = time.time() - t0 if live else i / src_fps
                keep = t >= t_next
                if keep:
                    j += 1
                    t_next = max(t_next + 1 / self.fps, t - 1 / self.fps)
                    for tid, kp in zip(ids, kps):
                        buf[tid].append(kp)
                if ids and keep and j % self.stride == 0:
                    self._analyze(i, ids, kps, buf, trackers, label)
                self._draw(r.orig_img, ids, kps, boxes, label)
                if i % 10 == 0:
                    self.status.update(khung=i, fps=round(i / (time.time() - t0), 1), so_nguoi=len(ids))
                if not isinstance(src, int) and "://" not in str(src):
                    time.sleep(max(0.0, 1 / 30 - 0.001))        # video file: giữ tốc độ xem được
        except Exception as e:                                # mất luồng camera, file hỏng...
            if sid == self.session:
                self.status["loi"] = str(e)[:200]
        finally:                                              # nhả webcam/RTSP ngay, không chờ dọn rác
            ds = getattr(getattr(pose, "predictor", None), "dataset", None)
            if hasattr(ds, "close"):
                try:
                    ds.close()
                except Exception as e:
                    print("Lỗi khi đóng nguồn:", e)
        if sid == self.session:
            self.status.update(dang_chay=False, khung=i)
            self.running = False

    def _analyze(self, i, ids, kps, buf, trackers, label):
        hips = {tid: kp[[11, 12], :2].mean(0) for tid, kp in zip(ids, kps)}
        for tid in ids:
            seq = np.array(buf[tid])
            if len(seq) < self.T // 2:
                continue
            # thiếu vai/hông (người ngồi sát camera) -> góc thân, vận tốc hông vô nghĩa: không kết luận
            if (seq[:, [5, 6, 11, 12], 2].min(1) >= 0.3).mean() < 0.5:
                label[tid] = (0, f"ID{tid} chua thay du vai + hong, hay lui ra xa")
                trackers[tid].update(0)
                continue
            others = [o for o in ids if o != tid and len(buf[o]) >= len(seq)]
            near = min(others, key=lambda o: np.linalg.norm(hips[o] - hips[tid]), default=None)
            tracks = [seq] + ([np.array(buf[near])[-len(seq):]] if near is not None else [])
            x = to_model_input(tracks, self.T)
            if x.shape[-1] < 2:
                x = np.concatenate([x, np.zeros_like(x)], -1)
            with torch.no_grad():
                probs = torch.softmax(self.model(torch.from_numpy(x).unsqueeze(0).to(self.dev)).masked_fill(self.absent, -1e4), 1)[0].cpu().numpy()
            res = assess(probs, seq, other=tracks[1] if len(tracks) > 1 else None,
                         alpha=self.cal["alpha"], thr=self.thr, fps=self.fps)
            new = trackers[tid].update(res["muc_id"])
            lvl = 2 if trackers[tid].active else min(res["muc_id"], 1)
            label[tid] = (lvl, f"ID{tid} {VN[res['lop_nghi_ngo']] if lvl else 'Binh thuong'}  R={res['R']:.2f}")
            if new or (res["muc_id"] >= 1 and (not self.events or self.events[0]["id"] != tid
                                               or self.events[0]["khung"] < i - 4 * self.stride)):
                self.events.appendleft({
                    "khung": i, "gio": time.strftime("%H:%M:%S"), "id": tid,
                    "muc": "Bất thường" if trackers[tid].active else res["muc"].replace("Nghi ngo", "Nghi ngờ"),
                    "hanh_vi": VN[res["lop_nghi_ngo"]], "R": res["R"], "P_DL": res["P_DL"], "P_XAI": res["P_XAI"],
                    "ly_do": res["giai_thich"], "xac_suat": {VN[c]: round(float(p), 3) for c, p in zip(CLASSES, probs)},
                })

    def _draw(self, frame, ids, kps, boxes, label):
        img = np.zeros_like(frame) if self.skeleton_only else frame.copy()
        for tid, kp, b in zip(ids, kps, boxes):
            lvl, txt = label.get(tid, (0, f"ID{tid} dang thu thap..."))
            c = COLORS[lvl]
            for p, q in EDGES:
                if kp[p, 2] > .3 and kp[q, 2] > .3:
                    cv2.line(img, tuple(map(int, kp[p, :2])), tuple(map(int, kp[q, :2])), c, 3)
            for x, y, cf in kp:
                if cf > .3:
                    cv2.circle(img, (int(x), int(y)), 3, (255, 255, 255), -1)
            cv2.rectangle(img, tuple(map(int, b[:2])), tuple(map(int, b[2:])), c, 2)
            (tw, th), _ = cv2.getTextSize(txt, cv2.FONT_HERSHEY_SIMPLEX, .55, 2)
            cv2.rectangle(img, (int(b[0]), int(b[1]) - th - 10), (int(b[0]) + tw + 6, int(b[1])), c, -1)
            cv2.putText(img, txt, (int(b[0]) + 3, int(b[1]) - 6), cv2.FONT_HERSHEY_SIMPLEX, .55, (255, 255, 255), 2)
        h, w = img.shape[:2]
        if w > 960:
            img = cv2.resize(img, (960, int(h * 960 / w)))
        ok, jpg = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 80])
        if ok:
            with self.lock:
                self.jpeg = jpg.tobytes()


# ====================================================================== web
app = FastAPI(title="Demo phát hiện hành vi bất thường")
P: Pipeline = None


@app.get("/", response_class=HTMLResponse)
def index():
    return open(os.path.join(os.path.dirname(__file__), "demo_ui.html"), encoding="utf-8").read()


@app.post("/start")
async def start(file: UploadFile = File(None), source: str = Form(""), skeleton_only: bool = Form(False)):
    if file is not None and file.filename:
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        path = os.path.join(UPLOAD_DIR, os.path.basename(file.filename))
        with open(path, "wb") as f:
            f.write(await file.read())
        src = path
    elif source.strip():
        s = source.strip()
        src = int(s) if s.isdigit() else s
    else:
        src = P.last_src                                     # ô trống -> chạy lại nguồn gần nhất (mặc định webcam)
    P.start(src, skeleton_only)
    return {"ok": True}


@app.post("/stop")
def stop():
    P.stop()
    return {"ok": True}


@app.get("/state")
def state():
    return {"status": P.status, "events": list(P.events)[:50],
            "info": {"mo_hinh": P.arch, "alpha": P.cal["alpha"], "beta": round(1 - P.cal["alpha"], 2),
                     "nguong": P.thr, "thiet_bi": P.dev}}


@app.get("/stream")
def stream():
    def gen():
        last = None
        while True:
            with P.lock:
                j = P.jpeg
            if j is not None and j is not last:
                last = j
                yield b"--f\r\nContent-Type: image/jpeg\r\n\r\n" + j + b"\r\n"
            time.sleep(0.03)
    return StreamingResponse(gen(), media_type="multipart/x-mixed-replace; boundary=f")


def main():
    global P
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", default="ckpt/gcn_mamba.pt")
    ap.add_argument("--calib", default="ckpt/xai_calibration.json")
    ap.add_argument("--pose", default="yolo26n-pose.pt")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8000)
    a = ap.parse_args()
    P = Pipeline(a.ckpt, a.calib, a.pose)
    print(f"Mở trình duyệt: http://{a.host}:{a.port}")
    uvicorn.run(app, host=a.host, port=a.port, log_level="warning")


if __name__ == "__main__":
    main()
