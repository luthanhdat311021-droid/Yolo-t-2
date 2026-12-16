"""
Thu thập + gán nhãn dữ liệu thật từ camera Imou (hoặc webcam / video) để huấn luyện.

  $env:IMOU_PASSWORD = "<Safety Code hoặc mật khẩu thiết bị>"
  python thu_thap_imou.py --imou-ip 192.168.1.50 --subject SV01
  python thu_thap_imou.py --source 0 --subject SV01            (thử bằng webcam)

Phím khi cửa sổ đang mở (người diễn xong một lần -> nhấn SPACE để kết thúc đoạn):
  1 binh_thuong   2 gan_giong_bat_thuong   3 te_nga   4 bat_dong_keo_dai   5 xo_xat
  SPACE  kết thúc đoạn đang quay (lưu)        BACKSPACE  hủy đoạn đang quay
  q      thoát

Mỗi đoạn được lưu thành data/school_videos/<subject>_<nhãn>_<giờ>.mp4 và thêm một dòng vào
data/school_labels.csv  (video,label,start_frame,end_frame,subject) - đúng định dạng convert_datasets.py video.
Quyền riêng tư: sau khi convert_datasets.py đã trích khung xương, xóa thư mục data/school_videos (không lưu video thô).
"""
import argparse
import csv
import os
import time
from urllib.parse import quote

import cv2

from data import CLASSES

KEYS = {ord(str(i + 1)): c for i, c in enumerate(CLASSES)}
OUT_DIR = "data/school_videos"
CSV_PATH = "data/school_labels.csv"


def imou_url(ip, channel=1, main_stream=False, user="admin", port=554):
    pw = os.environ.get("IMOU_PASSWORD")
    if not pw:
        raise SystemExit('Chưa đặt mật khẩu: $env:IMOU_PASSWORD = "<Safety Code>"')
    return (f"rtsp://{user}:{quote(pw, safe='')}@{ip}:{port}/cam/realmonitor"
            f"?channel={channel}&subtype={0 if main_stream else 1}")


def open_cap(src):
    os.environ.setdefault("OPENCV_FFMPEG_CAPTURE_OPTIONS", "rtsp_transport;tcp")   # RTSP qua TCP ổn định hơn qua Wi-Fi
    cap = cv2.VideoCapture(src, cv2.CAP_FFMPEG) if isinstance(src, str) else cv2.VideoCapture(src)
    if not cap.isOpened():
        raise SystemExit("Không mở được camera. Kiểm tra IP, mật khẩu, cùng mạng LAN, hoặc thử URL trong VLC (xem IMOU.md).")
    return cap


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--imou-ip")
    ap.add_argument("--imou-main", action="store_true", help="luồng chính (nét hơn)")
    ap.add_argument("--imou-channel", type=int, default=1)
    ap.add_argument("--source", help="thay cho --imou-ip: 0 = webcam, đường dẫn video, rtsp://...")
    ap.add_argument("--subject", required=True, help="mã người diễn (SV01, SV02...) - dùng để chia train/val theo người")
    ap.add_argument("--fps", type=float, default=15, help="fps ghi file")
    ap.add_argument("--max-s", type=float, default=30, help="đoạn dài hơn thì tự dừng")
    ap.add_argument("--auto-test-s", type=float, default=0, help="(kiểm thử) tự quay một đoạn nhãn 1 dài N giây rồi thoát")
    a = ap.parse_args()

    if a.imou_ip:
        src, shown = imou_url(a.imou_ip, a.imou_channel, a.imou_main), f"Imou {a.imou_ip}"
    elif a.source is not None:
        src = int(a.source) if a.source.isdigit() else a.source
        shown = str(src).split("@")[-1]
    else:
        raise SystemExit("Cần --imou-ip hoặc --source")

    os.makedirs(OUT_DIR, exist_ok=True)
    new_csv = not os.path.exists(CSV_PATH)
    fcsv = open(CSV_PATH, "a", newline="", encoding="utf-8")
    wr = csv.writer(fcsv)
    if new_csv:
        wr.writerow(["video", "label", "start_frame", "end_frame", "subject"])

    cap = open_cap(src)
    print("Đã kết nối:", shown)
    rec, label, path, n, t_start, saved = None, None, None, 0, 0, 0
    last_t, headless = 0.0, a.auto_test_s > 0
    if headless:
        label = CLASSES[0]

    def finish(keep):
        nonlocal rec, saved
        rec.release(); rec = None
        if keep and n >= a.fps:
            wr.writerow([path.replace("\\", "/"), label, 0, n, a.subject]); fcsv.flush(); saved += 1
            print(f"  ĐÃ LƯU {path} ({n} khung, {label})")
        else:
            os.remove(path); print("  hủy đoạn" + (" (quá ngắn)" if keep else ""))

    t0 = time.time()
    while True:
        ok, frame = cap.read()
        if not ok:
            print("Mất khung hình, thử kết nối lại...")
            cap.release(); time.sleep(2); cap = open_cap(src); continue
        now = time.time()
        if headless and rec is None and saved == 0:
            key = ord("1")
        else:
            key = -1
        if rec is not None and now - last_t >= 1 / a.fps:           # ghi đúng fps mục tiêu
            rec.write(frame); n += 1; last_t = now
            if now - t_start > a.max_s or (headless and now - t_start > a.auto_test_s):
                finish(True)
                if headless:
                    break
        if not headless:
            view = frame.copy()
            txt = f"DANG QUAY: {label}  {now - t_start:.1f}s  (SPACE luu, BACKSPACE huy)" if rec else \
                  "1 binh thuong | 2 gan giong | 3 te nga | 4 bat dong | 5 xo xat | q thoat"
            cv2.putText(view, txt, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 0, 255) if rec else (0, 255, 0), 2)
            cv2.putText(view, f"Nguoi: {a.subject} | da luu {saved} doan", (10, 58), cv2.FONT_HERSHEY_SIMPLEX, .6, (255, 255, 0), 2)
            if rec:
                cv2.circle(view, (view.shape[1] - 25, 25), 10, (0, 0, 255), -1)
            cv2.imshow("Thu thap du lieu - Imou", view)
            key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if key in KEYS and rec is None:
            label = KEYS[key]
            path = os.path.join(OUT_DIR, f"{a.subject}_{label}_{time.strftime('%Y%m%d_%H%M%S')}.mp4")
            h, w = frame.shape[:2]
            rec = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"), a.fps, (w, h))
            n, t_start, last_t = 0, now, 0.0
            print(f"Bắt đầu quay: {label}")
        elif key == 32 and rec is not None:
            finish(True)
        elif key == 8 and rec is not None:
            finish(False)
    if rec is not None:
        finish(True)
    cap.release(); fcsv.close(); cv2.destroyAllWindows()
    print(f"Xong. {saved} đoạn mới -> {CSV_PATH}")


if __name__ == "__main__":
    main()
