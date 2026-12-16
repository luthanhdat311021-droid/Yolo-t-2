"""
Pipeline 4 tầng chạy trên video / webcam / camera RTSP (Imou, Dahua, Hikvision...):
  Tầng 1: YOLO26-pose + ByteTrack (Ultralytics) -> 17 khớp mỗi ID, Kalman làm mượt
  Tầng 2: Skeleton GCN + Mamba -> xác suất hành vi
  Tầng 3: hệ luật XAI kiểm chứng chéo + giải thích
  Tầng 4: máy trạng thái cảnh báo

  python infer_video.py --source video.mp4 --ckpt ckpt/best.pt
  python infer_video.py --source 0 --ckpt ckpt/best.pt --show                       (webcam)

  Camera Imou (mật khẩu = Safety Code in trên tem camera, hoặc mật khẩu thiết bị đã đổi):
    $env:IMOU_PASSWORD = "<mật khẩu>"      (PowerShell, không ghi mật khẩu vào lệnh/mã nguồn)
    python infer_video.py --imou-ip 192.168.1.50 --ckpt ckpt/best.pt --show
  Xem IMOU.md để biết cách lấy IP và bật RTSP.
"""
import argparse
import os
import time
from collections import defaultdict, deque

import numpy as np
import torch

from data import CLASSES, to_model_input
from model import SkeletonGCNMamba
from xai_rules import AlertStateMachine, explain


def imou_url(ip, port=554, user="admin", channel=1, substream=True):
    """URL RTSP chuẩn của Imou (dùng chung chuẩn Dahua). subtype=1: luồng phụ độ phân giải thấp, nhẹ cho thiết bị biên."""
    pw = os.environ.get("IMOU_PASSWORD")
    if not pw:
        raise SystemExit("Chưa đặt biến môi trường IMOU_PASSWORD (Safety Code / mật khẩu thiết bị).")
    from urllib.parse import quote
    return (f"rtsp://{user}:{quote(pw, safe='')}@{ip}:{port}/cam/realmonitor"
            f"?channel={channel}&subtype={1 if substream else 0}")


def hide_pw(src):
    s = str(src)
    if "@" in s and "://" in s:
        head, tail = s.split("://", 1)
        return f"{head}://***@{tail.split('@', 1)[1]}"
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", help="đường dẫn video, số webcam (0) hoặc URL rtsp://")
    ap.add_argument("--imou-ip", help="IP camera Imou trong mạng LAN (thay cho --source)")
    ap.add_argument("--imou-main", action="store_true", help="dùng luồng chính (nét hơn, nặng hơn)")
    ap.add_argument("--imou-channel", type=int, default=1)
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--pose", default="yolo26n-pose.pt", help="đối chứng: yolo11n-pose.pt")
    ap.add_argument("--T", type=int, default=48)
    ap.add_argument("--stride", type=int, default=8, help="chạy Tầng 2 mỗi N khung để tiết kiệm tài nguyên")
    ap.add_argument("--fps", type=int, default=15, help="fps mô hình được huấn luyện")
    ap.add_argument("--cam-fps", type=float, default=0,
                    help="fps thật của camera (Imou thường 15-25); >fps thì tự bỏ bớt khung cho khớp 15 fps")
    ap.add_argument("--show", action="store_true", help="hiện cửa sổ có khung xương + nhãn (nhấn q để thoát)")
    ap.add_argument("--verbose", action="store_true", help="in dự đoán mỗi lần chạy Tầng 2")
    ap.add_argument("--max-frames", type=int, default=0)
    ap.add_argument("--reconnect", type=int, default=10, help="số lần thử kết nối lại khi mất luồng RTSP")
    a = ap.parse_args()

    if a.imou_ip:
        src = imou_url(a.imou_ip, channel=a.imou_channel, substream=not a.imou_main)
    elif a.source:
        src = int(a.source) if a.source.isdigit() else a.source
    else:
        raise SystemExit("Cần --source hoặc --imou-ip")
    is_stream = isinstance(src, int) or str(src).lower().startswith(("rtsp://", "http://", "https://"))
    vid_stride = max(int(round(a.cam_fps / a.fps)), 1) if a.cam_fps else 1
    if a.show:
        import cv2

    from ultralytics import YOLO
    pose = YOLO(a.pose)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    model = SkeletonGCNMamba(num_classes=len(CLASSES)).to(dev).eval()
    model.load_state_dict(torch.load(a.ckpt, map_location=dev)["model"])

    buf = defaultdict(lambda: deque(maxlen=a.T))
    alarms = defaultdict(lambda: AlertStateMachine(fps=a.fps / a.stride))
    last_label = {}
    frame_i, tries, stop = 0, 0, False
    print("Nguồn:", hide_pw(src), "| vid_stride =", vid_stride, flush=True)

    while not stop:
        try:
            t0 = time.time()
            for r in pose.track(src, stream=True, tracker="bytetrack.yaml", persist=True, classes=[0],
                                vid_stride=vid_stride, verbose=False):
                tries = 0
                frame_i += 1
                if a.max_frames and frame_i > a.max_frames:
                    stop = True; break
                if frame_i % 150 == 0:
                    print(f"[khung {frame_i}] tốc độ xử lý ≈ {150 / (time.time() - t0):.1f} khung/giây", flush=True)
                    t0 = time.time()
                if a.show:
                    img = r.plot()
                    if r.boxes is not None and r.boxes.id is not None:
                        for tid, b in zip(r.boxes.id.int().tolist(), r.boxes.xyxy.cpu().numpy()):
                            if tid in last_label:
                                cv2.putText(img, last_label[tid], (int(b[0]), int(b[3]) + 22),
                                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
                    cv2.imshow("Giam sat - YOLO26-pose + GCN-Mamba", img)
                    if cv2.waitKey(1) & 0xFF == ord("q"):
                        stop = True; break
                if r.boxes is None or r.boxes.id is None or r.keypoints is None:
                    continue
                ids = r.boxes.id.int().tolist()
                kps = r.keypoints.data.cpu().numpy()  # (n, 17, 3) pixel x, y, conf
                for tid, kp in zip(ids, kps):
                    buf[tid].append(kp)
                if frame_i % a.stride:
                    continue
                for tid in ids:
                    seq = np.array(buf[tid])
                    if len(seq) < a.T // 2:
                        continue
                    x = torch.from_numpy(to_model_input([seq], a.T)).unsqueeze(0).to(dev)  # (1,3,T,17,1)
                    with torch.no_grad():
                        probs = torch.softmax(model(x), 1)[0].cpu().numpy()
                    res = explain(probs, seq, context={}, fps=a.fps)
                    level = alarms[tid].update(res["R"])
                    last_label[tid] = f"{res['lop']} {probs.max():.2f} R={res['R']}"
                    if a.verbose:
                        print(f"[khung {frame_i}] ID {tid}: {last_label[tid]}", flush=True)
                    if level:
                        print(f"[khung {frame_i}] ID {tid} | CẢNH BÁO {level} | {res['lop']} | R={res['R']} "
                              f"(DL={res['P_DL']}, XAI={res['P_XAI']}) | lý do: {'; '.join(res['giai_thich'])}",
                              flush=True)
            else:
                if not is_stream:
                    break                                       # hết file video
        except (ConnectionError, OSError, RuntimeError) as e:
            if not is_stream:
                raise
            print("Lỗi luồng camera:", str(e).replace(str(src), hide_pw(src))[:200], flush=True)
        if stop or not is_stream:
            break
        tries += 1
        if tries > a.reconnect:
            print("Mất kết nối camera quá nhiều lần, dừng."); break
        print(f"Mất luồng, thử kết nối lại ({tries}/{a.reconnect}) sau 5 giây...", flush=True)
        buf.clear()                                             # ID mới sau khi nối lại
        time.sleep(5)


if __name__ == "__main__":
    main()
