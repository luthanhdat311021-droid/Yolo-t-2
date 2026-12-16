"""
Chuyển các bộ dữ liệu công khai + video tự quay về định dạng huấn luyện của Skeleton GCN + Mamba.

Đầu ra mỗi bộ: một file .npz gồm
    X      (N, 3, T, 17, M)  float32  - đã qua Kalman + chuẩn hóa hộp bao (giống hệt lúc suy luận)
    y      (N,)              int64    - chỉ số lớp trong data.CLASSES
    group  (N,)              str      - người/kịch bản, dùng để chia train/val không trùng người

Các lệnh:
  python convert_datasets.py ntu    --root D:/NTU/nturgb+d_skeletons          --out data/raw/ntu.npz
  python convert_datasets.py urfall --root D:/URFall                          --out data/raw/urfall.npz
  python convert_datasets.py le2i   --root D:/Le2i                            --out data/raw/le2i.npz
  python convert_datasets.py video  --csv  data/school_labels.csv             --out data/raw/school.npz
  python convert_datasets.py split  --inputs data/raw/ntu.npz data/raw/urfall.npz data/raw/le2i.npz --out data/public
  python convert_datasets.py split  --inputs data/raw/school.npz --out data/school

Chi tiết cấu trúc thư mục mong đợi: xem DATASETS.md
"""
import argparse
import csv
import glob
import os
import re
from collections import Counter

import numpy as np

from data import CLASSES, to_model_input

C = {n: i for i, n in enumerate(CLASSES)}
T_WIN = 48          # 48 khung @ 15 fps ≈ 3,2 giây (khớp infer_video.py)
TARGET_FPS = 15
M_PERSONS = 2


# =====================================================================================
# 1. NTU RGB+D 60/120  (.skeleton, Kinect v2 25 khớp)  ->  COCO-17
# =====================================================================================
# Kinect: 0 SpineBase 1 SpineMid 2 Neck 3 Head 4 ShoulderL 5 ElbowL 6 WristL 7 HandL 8 ShoulderR 9 ElbowR
#         10 WristR 11 HandR 12 HipL 13 KneeL 14 AnkleL 15 FootL 16 HipR 17 KneeR 18 AnkleR 19 FootR 20 SpineShoulder ...
COCO_FROM_KINECT = {5: 4, 6: 8, 7: 5, 8: 9, 9: 6, 10: 10, 11: 12, 12: 16, 13: 13, 14: 17, 15: 14, 16: 18}
# mắt/tai (1-4) không có trong Kinect -> suy ra từ Head, độ tin cậy thấp hơn

# Ánh xạ mã hành động NTU -> lớp của đề tài. Lớp không có trong NTU (lảng vảng, xâm nhập vùng cấm,
# bất động kéo dài) lấy từ UR Fall / Le2i / video tự quay. Có thể sửa danh sách này tùy ý.
NTU_ACTIONS = {
    43: "te_nga",                                            # A043 falling down
    50: "xo_xat", 51: "xo_xat", 52: "xo_xat",                # A050 đấm/tát, A051 đá, A052 xô đẩy
    106: "xo_xat", 107: "xo_xat", 108: "xo_xat",             # NTU-120: đánh bằng vật, vung dao, xô ngã người khác
    1: "binh_thuong", 8: "gan_giong_bat_thuong", 9: "binh_thuong",    # uống nước, ngồi xuống, đứng dậy
    11: "binh_thuong", 12: "binh_thuong", 28: "binh_thuong", # đọc sách, viết, gọi điện
    29: "binh_thuong", 32: "binh_thuong", 59: "binh_thuong", # chơi điện thoại, gõ phím, đi về phía nhau
    16: "gan_giong_bat_thuong", 17: "gan_giong_bat_thuong",  # mang/cởi giày (cúi người) -> lớp gần giống bất thường
    6: "gan_giong_bat_thuong", 7: "gan_giong_bat_thuong",    # nhặt đồ, ném (cúi người, vung tay)
}
NTU_NAME = re.compile(r"S(\d{3})C(\d{3})P(\d{3})R(\d{3})A(\d{3})")


def read_ntu_skeleton(path):
    """Trả về mảng (T, M, 17, 3) tọa độ ảnh màu 1920x1080 (pixel) + độ tin cậy."""
    with open(path) as f:
        lines = f.read().split("\n")
    i = 0
    n_frames = int(lines[i]); i += 1
    frames = []
    for _ in range(n_frames):
        n_bodies = int(lines[i]); i += 1
        bodies = {}
        for _ in range(n_bodies):
            body_id = lines[i].split()[0]; i += 1
            n_j = int(lines[i]); i += 1
            k = np.zeros((25, 3))
            for j in range(n_j):
                v = lines[i].split(); i += 1
                state = int(v[11])                            # 0 không theo dõi, 1 suy đoán, 2 theo dõi
                k[j] = [float(v[5]), float(v[6]), {0: 0.0, 1: 0.5, 2: 1.0}[state]]
            bodies[body_id] = k
        frames.append(bodies)
    # giữ M người xuất hiện nhiều nhất
    cnt = Counter(b for fr in frames for b in fr)
    ids = [b for b, _ in cnt.most_common(M_PERSONS)]
    out = np.zeros((n_frames, M_PERSONS, 17, 3), np.float32)
    for t, fr in enumerate(frames):
        for m, b in enumerate(ids):
            if b in fr:
                out[t, m] = kinect25_to_coco17(fr[b])
    return out


def kinect25_to_coco17(k):
    c = np.zeros((17, 3))
    for coco, kin in COCO_FROM_KINECT.items():
        c[coco] = k[kin]
    head, neck = k[3], k[2]
    w = np.linalg.norm(k[4, :2] - k[8, :2]) * 0.15            # độ lệch mắt/tai theo bề rộng vai
    side = np.sign(k[4, 0] - k[8, 0]) or 1.0                  # phía trái của người trong ảnh
    up = (head[:2] - neck[:2]) * 0.2
    c[0, :2] = head[:2] + up                                  # mũi
    c[1, :2] = head[:2] + up + [side * w * .5, 0]; c[2, :2] = head[:2] + up - [side * w * .5, 0]
    c[3, :2] = head[:2] + [side * w, 0];           c[4, :2] = head[:2] - [side * w, 0]
    c[0:5, 2] = head[2] * 0.6
    return c


def best_center(seq, label):
    """Chọn tâm cửa sổ: với té ngã lấy thời điểm hông hạ nhanh nhất, còn lại lấy giữa clip."""
    T = len(seq)
    if label == "te_nga" and T > 2:
        hip = seq[:, 0, [11, 12], 1].mean(1)
        return int(np.argmax(np.diff(hip))) + 1
    return T // 2


def cut_window(seq, center, T=T_WIN):
    """seq: (T_all, M, 17, 3) -> (3, T, 17, M) đã tiền xử lý."""
    s = max(0, min(center - T // 2, len(seq) - T))
    w = seq[s:s + T]
    persons = [w[:, m] for m in range(w.shape[1])]
    return to_model_input(persons, T)


def convert_ntu(a):
    X, y, g = [], [], []
    files = sorted(glob.glob(os.path.join(a.root, "**", "*.skeleton"), recursive=True))
    missing = set()
    if a.missing_list and os.path.exists(a.missing_list):        # danh sách mẫu lỗi do NTU công bố
        missing = {l.strip() for l in open(a.missing_list) if l.strip()}
    for n, p in enumerate(files):
        name = os.path.basename(p).split(".")[0]
        m = NTU_NAME.match(name)
        if not m or name in missing:
            continue
        act, performer = int(m.group(5)), int(m.group(3))
        label = NTU_ACTIONS.get(act)
        if label is None:
            continue
        try:
            seq = read_ntu_skeleton(p)
        except (ValueError, IndexError):
            print("bỏ qua file lỗi:", p); continue
        seq = seq[::2]                                        # 30 fps -> 15 fps
        if len(seq) < 8 or seq[..., 2].sum() == 0:
            continue
        X.append(cut_window(seq, best_center(seq, label))); y.append(C[label]); g.append(f"ntu_P{performer:03d}")
        if n % 500 == 0:
            print(f"{n}/{len(files)}")
    save(a.out, X, y, g)


# =====================================================================================
# 2. Trích khung xương từ video/ảnh bằng YOLO26-pose + ByteTrack (dùng cho UR Fall, Le2i, video tự quay)
# =====================================================================================
_POSE = None


def pose_model(weights):
    global _POSE
    if _POSE is None:
        from ultralytics import YOLO
        _POSE = YOLO(weights)
    return _POSE


def iter_frames(src):
    """src: file video hoặc thư mục ảnh. Trả về (ảnh, fps)."""
    import cv2
    if os.path.isdir(src):
        imgs = sorted(glob.glob(os.path.join(src, "*.png")) + glob.glob(os.path.join(src, "*.jpg")))
        for p in imgs:
            yield cv2.imread(p), 30.0
    else:
        cap = cv2.VideoCapture(src)
        fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
        while True:
            ok, fr = cap.read()
            if not ok:
                break
            yield fr, fps
        cap.release()


def extract_keypoints(src, weights, cache_dir=None):
    """Trả về (kps (T, M, 17, 3) pixel, fps) – M người có thời gian xuất hiện dài nhất. Có cache .npz."""
    if cache_dir:
        os.makedirs(cache_dir, exist_ok=True)
        key = re.sub(r"[^\w.-]", "_", os.path.abspath(src))[-150:] + ".npz"
        cp = os.path.join(cache_dir, key)
        if os.path.exists(cp):
            d = np.load(cp); return d["kps"], float(d["fps"])
    model = pose_model(weights)
    per_frame, fps, first = [], 25.0, True
    for fr, fps in iter_frames(src):
        if fr is None:
            per_frame.append({}); continue
        # persist=False ở khung đầu -> khởi tạo lại ByteTrack cho mỗi video (ID không lẫn giữa các video)
        r = model.track(fr, persist=not first, tracker="bytetrack.yaml", classes=[0], verbose=False)[0]
        first = False
        d = {}
        if r.boxes is not None and r.boxes.id is not None and r.keypoints is not None:
            for tid, kp in zip(r.boxes.id.int().tolist(), r.keypoints.data.cpu().numpy()):
                d[tid] = kp
        per_frame.append(d)
    cnt = Counter(t for d in per_frame for t in d)
    ids = [t for t, _ in cnt.most_common(M_PERSONS)]
    kps = np.zeros((len(per_frame), M_PERSONS, 17, 3), np.float32)
    for t, d in enumerate(per_frame):
        for m, tid in enumerate(ids):
            if tid in d:
                kps[t, m] = d[tid]
    if cache_dir:
        np.savez_compressed(cp, kps=kps, fps=fps)
    return kps, fps


def resample(kps, frame_labels, fps):
    step = max(int(round(fps / TARGET_FPS)), 1)
    return kps[::step], (frame_labels[::step] if frame_labels is not None else None)


def windows_from_frame_labels(kps, lab, stride, group, X, y, g, transition="te_nga"):
    """
    lab theo khung: -1 bình thường/chưa ngã, 0 đang ngã (chuyển tiếp), 1 nằm trên sàn.
    Cửa sổ chứa pha ngã ở nửa giữa -> te_nga; ≥ 90% khung nằm -> bat_dong_keo_dai; toàn -1 -> binh_thuong.
    """
    T = T_WIN
    if len(kps) < T // 2:                                      # video quá ngắn/rỗng
        return
    for s in range(0, max(len(kps) - T, 0) + 1, stride):
        wl = lab[s:s + T]
        mid = wl[T // 4: 3 * T // 4]
        if (mid == 0).sum() >= 2:
            label = transition
        elif (wl == 1).mean() >= 0.9:
            label = "bat_dong_keo_dai"
        elif (wl == -1).all():
            label = "binh_thuong"
        else:
            continue                                           # cửa sổ mơ hồ -> bỏ
        w = kps[s:s + T]
        if w[:, 0, :, 2].mean() < 0.05:                        # không thấy người
            continue
        X.append(to_model_input([w[:, m] for m in range(w.shape[1])], T)); y.append(C[label]); g.append(group)


# =====================================================================================
# 3. UR Fall Detection (cam0 RGB + urfall-cam0-falls.csv / urfall-cam0-adls.csv)
# =====================================================================================
def convert_urfall(a):
    labels = {}
    for csvf in glob.glob(os.path.join(a.root, "urfall-cam0-*.csv")):
        for row in csv.reader(open(csvf)):
            if len(row) < 3 or not row[1].strip().lstrip("-").isdigit():
                continue
            labels.setdefault(row[0].strip(), {})[int(row[1])] = int(row[2])
    X, y, g = [], [], []
    seqs = sorted(d for d in glob.glob(os.path.join(a.root, "*-cam0-rgb*")) if os.path.isdir(d) or d.endswith((".mp4", ".avi")))
    if not seqs:
        print("Không thấy thư mục *-cam0-rgb. Hãy giải nén các file fall-XX-cam0-rgb.zip / adl-XX-cam0-rgb.zip vào", a.root)
    for src in seqs:
        name = re.match(r"((?:fall|adl)-\d+)", os.path.basename(src)).group(1)
        kps, fps = extract_keypoints(src, a.pose, a.cache)
        fl = labels.get(name)
        if fl:
            lab = np.array([fl.get(i + 1, -1) for i in range(len(kps))])
        else:
            lab = np.full(len(kps), -1)                        # ADL không có nhãn -> bình thường
        kps, lab = resample(kps, lab, 30.0)
        n0 = len(X)
        # ADL: pha chuyển tiếp là người CHỦ ĐỘNG nằm/ngồi xuống, không phải té ngã
        windows_from_frame_labels(kps, lab, a.stride, f"urfall_{name}", X, y, g,
                                  "te_nga" if name.startswith("fall") else "gan_giong_bat_thuong")
        print(name, "->", len(X) - n0, "mẫu")
    save(a.out, X, y, g)


# =====================================================================================
# 4. Le2i Fall Detection (…/Videos/*.avi + …/Annotation_files/*.txt)
# =====================================================================================
def convert_le2i(a):
    X, y, g = [], [], []
    vids = sorted(glob.glob(os.path.join(a.root, "**", "*.avi"), recursive=True))
    for v in vids:
        scene = os.path.relpath(v, a.root).split(os.sep)[0]
        ann = os.path.join(os.path.dirname(os.path.dirname(v)), "Annotation_files",
                           os.path.splitext(os.path.basename(v))[0] + ".txt")
        if not os.path.exists(ann):
            print("không có nhãn, bỏ qua:", v); continue
        lines = [l.strip() for l in open(ann) if l.strip()]
        try:
            start, end = int(lines[0]), int(lines[1])
        except (ValueError, IndexError):
            print("nhãn lỗi, bỏ qua:", ann); continue
        kps, fps = extract_keypoints(v, a.pose, a.cache)
        lab = np.full(len(kps), -1)
        if start > 0 and end > 0:                              # khung đánh số từ 1
            lab[start - 1:end] = 0
            lab[end:] = 1                                      # sau khi ngã: nằm trên sàn
        kps, lab = resample(kps, lab, fps)
        n0 = len(X)
        windows_from_frame_labels(kps, lab, a.stride, f"le2i_{scene}_{os.path.basename(v)}", X, y, g)
        print(os.path.relpath(v, a.root), "->", len(X) - n0, "mẫu")
    save(a.out, X, y, g)


# =====================================================================================
# 5. Video tự quay tại trường: CSV  video,label,start_frame,end_frame,subject
# =====================================================================================
def convert_video(a):
    X, y, g = [], [], []
    for row in csv.DictReader(open(a.csv, encoding="utf-8-sig")):
        label = row["label"].strip()
        assert label in C, f"nhãn '{label}' không hợp lệ, phải thuộc {CLASSES}"
        kps, fps = extract_keypoints(row["video"].strip(), a.pose, a.cache)
        s = int(row.get("start_frame") or 0)
        e = int(row.get("end_frame") or len(kps))
        seg, _ = resample(kps[s:e], None, fps)
        n0 = len(X)
        if len(seg) < T_WIN // 2:
            print(row["video"], "quá ngắn/không đọc được, bỏ qua"); continue
        for st in range(0, max(len(seg) - T_WIN, 0) + 1, a.stride):
            w = seg[st:st + T_WIN]
            if w[:, 0, :, 2].mean() < 0.05:
                continue
            X.append(to_model_input([w[:, m] for m in range(w.shape[1])], T_WIN)); y.append(C[label])
            g.append("school_" + row.get("subject", "unknown").strip())
        print(row["video"], label, "->", len(X) - n0, "mẫu")
    save(a.out, X, y, g)


# =====================================================================================
# 6. Gộp + chia train/val theo người (không để một người ở cả hai tập)
# =====================================================================================
def split(a):
    X, y, g = [], [], []
    for p in a.inputs:
        d = np.load(p, allow_pickle=False)
        X.append(d["X"]); y.append(d["y"]); g.append(d["group"])
    X, y, g = np.concatenate(X), np.concatenate(y), np.concatenate(g)
    groups = np.unique(g)
    rng = np.random.default_rng(a.seed)
    rng.shuffle(groups)
    n_val = max(1, int(round(len(groups) * a.val_ratio)))
    val_g = set(groups[:n_val])
    is_val = np.array([x in val_g for x in g])
    for name, mask in (("train", ~is_val), ("val", is_val)):
        os.makedirs(os.path.join(a.out, name), exist_ok=True)
        np.save(os.path.join(a.out, name, "X.npy"), X[mask])
        np.save(os.path.join(a.out, name, "y.npy"), y[mask])
        print(f"{name}: {mask.sum()} mẫu, {len(set(g[mask]))} người/kịch bản | " +
              ", ".join(f"{CLASSES[k]}={v}" for k, v in sorted(Counter(y[mask]).items())))


def save(out, X, y, g):
    if not X:
        print("KHÔNG tạo được mẫu nào - kiểm tra lại đường dẫn / cấu trúc thư mục."); return
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    np.savez_compressed(out, X=np.stack(X).astype(np.float32), y=np.array(y, np.int64), group=np.array(g))
    print(f"Đã lưu {out}: {len(y)} mẫu |", ", ".join(f"{CLASSES[k]}={v}" for k, v in sorted(Counter(y).items())))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("ntu", "urfall", "le2i", "video"):
        p = sub.add_parser(name)
        p.add_argument("--out", required=True)
        p.add_argument("--stride", type=int, default=16, help="bước trượt cửa sổ (khung @15fps)")
        p.add_argument("--pose", default="yolo26n-pose.pt")
        p.add_argument("--cache", default="data/cache", help="lưu khung xương đã trích để chạy lại nhanh")
        if name == "video":
            p.add_argument("--csv", required=True)
        else:
            p.add_argument("--root", required=True)
        if name == "ntu":
            p.add_argument("--missing-list", help="NTU_RGBD_samples_with_missing_skeletons.txt")
    p = sub.add_parser("split")
    p.add_argument("--inputs", nargs="+", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--val-ratio", type=float, default=0.2)
    p.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    {"ntu": convert_ntu, "urfall": convert_urfall, "le2i": convert_le2i, "video": convert_video, "split": split}[a.cmd](a)


if __name__ == "__main__":
    main()
