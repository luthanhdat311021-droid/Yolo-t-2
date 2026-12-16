"""Authoring helper for the 13 SVG pages (writes svg_output/*.svg)."""
import os
from xml.sax.saxutils import escape

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "svg_output")
os.makedirs(OUT, exist_ok=True)

BG, BG2, PRI, ACC, ACC2, TXT, TXT2, DIV = "#FBFAF5", "#EEF5FB", "#2E3E8C", "#E98A62", "#3BA7DD", "#34434A", "#6B7A80", "#D9E2E8"
MINT, PEACH, SKY, SAND = "#E6F4EC", "#FCEDE6", "#E7F3FB", "#FBF3DF"
FONT = "Arial, sans-serif"
TOPIC = "Đề cương NCKH · Phát hiện hành vi bất thường bằng AI"


def wrap(text, width, size, k=0.53):
    maxc = max(4, int(width / (size * k)))
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if len(t) > maxc and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


def T(x, y, text, size=18, fill=TXT, weight="normal", anchor="start", width=None, lh=1.4):
    lines = wrap(text, width, size) if width else [text]
    if len(lines) == 1:
        return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
                f'text-anchor="{anchor}">{escape(lines[0])}</text>'), 1
    sp = "".join(
        f'<tspan x="{x}" dy="{0 if i == 0 else round(size * lh, 1)}">{escape(l)}</tspan>' for i, l in enumerate(lines))
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}">{sp}</text>'), len(lines)


def t(*a, **k):
    return T(*a, **k)[0]


def icon(name, x, y, s=36, fill=PRI):
    return f'<use data-icon="tabler-outline/{name}" x="{x}" y="{y}" width="{s}" height="{s}" fill="{fill}"/>'


def rect(x, y, w, h, fill, rx=16, stroke=None):
    st = f' stroke="{stroke}" stroke-width="1.5"' if stroke else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{st}/>'


def pill(x, y, text, fill=ACC, color="#FFFFFF", size=13):
    w = int(len(text) * size * 0.62) + 24
    return rect(x, y, w, 26, fill, 13) + t(x + w / 2, y + 18, text, size, color, "bold", "middle")


def group(gid, bounds, body, role=None):
    r = f' data-pptx-role="{role}"' if role else ""
    b = " ".join(str(int(v)) for v in bounds)
    return f'<g id="{gid}" data-pptx-bounds="{b}"{r}>{body}</g>'


def page(n, name, role, title, body, chrome=True):
    parts = [f'<rect id="bg" data-pptx-role="background" x="0" y="0" width="1280" height="720" fill="{BG}"/>',
             f'<circle id="deco-a" data-pptx-role="decoration" cx="1290" cy="730" r="150" fill="{MINT}"/>',
             f'<circle id="deco-b" data-pptx-role="decoration" cx="-30" cy="-30" r="110" fill="{SKY}"/>']
    if chrome:
        parts.append(group("title", (64, 36, 980, 84),
                           rect(64, 46, 56, 6, ACC, 3) + t(64, 96, title, 34, PRI, "bold")))
        parts.append(group("logo", (1060, 34, 156, 60),
                           '<image href="../images/tdmu_logo.png" x="1062" y="36" width="150" height="56" '
                           'preserveAspectRatio="xMidYMid meet"/>', "logo"))
        parts.append(group("footer", (64, 682, 1152, 26),
                           t(64, 700, TOPIC, 13, TXT2) + t(1216, 700, f"{n:02d} / 13", 13, TXT2, "bold", "end"),
                           "footer"))
    parts.append(body)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720" '
           f'font-family="{FONT}" data-pptx-page-role="{role}">' + "".join(parts) + "</svg>")
    with open(os.path.join(OUT, f"{n:02d}_{name}.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


# ---------- P01 cover ----------
def skeleton(cx, top, s=1.0, col=PRI, joint=ACC2):
    J = {"head": (0, 0), "neck": (0, 38), "ls": (-34, 48), "rs": (34, 48), "le": (-50, 100), "re": (52, 96),
         "lw": (-58, 150), "rw": (70, 140), "hip": (0, 150), "lh": (-24, 156), "rh": (24, 156),
         "lk": (-30, 226), "rk": (32, 224), "la": (-34, 296), "ra": (40, 294)}
    P = {k: (cx + v[0] * s, top + v[1] * s) for k, v in J.items()}
    bones = [("neck", "ls"), ("neck", "rs"), ("ls", "le"), ("le", "lw"), ("rs", "re"), ("re", "rw"), ("neck", "hip"),
             ("hip", "lh"), ("hip", "rh"), ("lh", "lk"), ("lk", "la"), ("rh", "rk"), ("rk", "ra")]
    out = "".join(f'<line x1="{P[a][0]:.1f}" y1="{P[a][1]:.1f}" x2="{P[b][0]:.1f}" y2="{P[b][1]:.1f}" '
                  f'stroke="{col}" stroke-width="{4 * s:.1f}" stroke-linecap="round"/>' for a, b in bones)
    out += f'<circle cx="{P["head"][0]:.1f}" cy="{P["head"][1]:.1f}" r="{18 * s:.1f}" fill="none" stroke="{col}" stroke-width="{4 * s:.1f}"/>'
    out += "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{6 * s:.1f}" fill="{joint}"/>'
                   for k, (x, y) in P.items() if k != "head")
    return out


body = (group("cover-logo", (64, 48, 300, 112), '<image href="../images/tdmu_logo.png" x="64" y="52" width="290" '
              'height="108" preserveAspectRatio="xMidYMid meet"/>', "logo")
        + group("cover-title", (64, 190, 760, 330),
                pill(64, 196, "THUYẾT MINH ĐỀ CƯƠNG NCKH SINH VIÊN · NĂM HỌC 2026–2027")
                + T(64, 282, "Nghiên cứu ứng dụng trí tuệ nhân tạo trong phát hiện hành vi bất thường", 44, PRI,
                    "bold", width=740, lh=1.25)[0]
                + t(64, 470, "Skeleton GCN + Mamba kết hợp AI giải thích được (XAI)", 22, ACC2, "bold"))
        + group("cover-team", (64, 540, 760, 130),
                rect(64, 540, 760, 124, "#FFFFFF", 16, DIV)
                + t(88, 574, "GVHD: TS. Huỳnh Nguyễn Thành Luân", 18, TXT, "bold")
                + t(88, 604, "Nhóm: Đinh Thị Thu Trang (nhóm trưởng) · Lữ Thành Đạt", 16, TXT)
                + t(88, 628, "Nguyễn Phạm Đại Phúc · Trịnh Phan Anh Khoa", 16, TXT)
                + t(88, 652, "Viện Công nghệ số · Trường ĐH Thủ Dầu Một · Nghiên cứu ứng dụng · 09/2026 – 03/2027", 14, TXT2))
        + group("cover-visual", (880, 120, 336, 520),
                '<circle cx="1048" cy="380" r="230" fill="#EAF2FA"/>'
                + skeleton(1048, 200, 1.05)
                + rect(926, 590, 244, 40, "#FFFFFF", 20, DIV)
                + t(1048, 616, "Khung xương 17 điểm khớp", 14, TXT2, "bold", "middle")))
page(1, "cover", "cover", "", body, chrome=False)

# ---------- P02 ----------
cards = [("clock", "~20 phút", "Sau khoảng 20 phút theo dõi liên tục, khả năng phát hiện sự kiện của người trực giảm rõ rệt (Green, 1999)", SKY),
         ("eye", "Hàng chục", "màn hình một bảo vệ phải theo dõi cùng lúc, rất dễ bỏ sót sự cố", MINT),
         ("camera", "Xem lại", "Camera chủ yếu dùng sau khi sự việc đã xảy ra, không kịp can thiệp", PEACH)]
b = ""
for i, (ic, big, d, c) in enumerate(cards):
    x = 64 + i * 392
    b += group(f"fact-{i+1}", (x, 150, 368, 270),
               rect(x, 150, 368, 262, c) + icon(ic, x + 28, 176, 40) + t(x + 28, 262, big, 36, PRI, "bold")
               + T(x + 28, 300, d, 17, TXT, width=316)[0])
b += group("need", (64, 440, 1152, 230),
           rect(64, 448, 1152, 214, "#FFFFFF", 16, DIV)
           + icon("alert-triangle", 92, 474, 36, ACC)
           + t(144, 500, "Cần phát hiện sớm các hành vi nguy hiểm", 22, PRI, "bold")
           + t(144, 540, "Té ngã là nguyên nhân hàng đầu gây thương tích ở người cao tuổi; chờ hỗ trợ càng lâu, hậu quả càng nặng", 17, TXT)
           + t(144, 586, "Chủ trương: Nghị quyết 57-NQ/TW – đột phá KH-CN, chuyển đổi số, ứng dụng AI", 17, TXT)
           + t(144, 620, "Ràng buộc: Luật Bảo vệ dữ liệu cá nhân 2025 – yêu cầu xử lý hình ảnh chặt chẽ", 17, TXT))
page(2, "urgency", "content", "Camera có ở khắp nơi, nhưng sự cố vẫn bị bỏ sót", b)

# ---------- P03 ----------
lims = [("Trừ nền, ngưỡng", "Nhạy ánh sáng, dễ báo động giả"),
        ("Học sâu thuần RGB (3D-CNN, Two-Stream)", "Tốn tài nguyên, phụ thuộc nền, khó chạy thời gian thực"),
        ("Chỉ phát hiện “có người”, “có vật thể”", "Không hiểu chuyển động và cấu trúc cơ thể"),
        ("Nhãn nhị phân bình thường/bất thường", "Không có mức nguy cơ, khó ưu tiên xử lý"),
        ("Lưu và truyền video thô", "Rủi ro về quyền riêng tư")]
b = ""
for i, (h, d) in enumerate(lims):
    y = 146 + i * 82
    b += group(f"limit-{i+1}", (64, y, 720, 74),
               rect(64, y, 720, 70, "#FFFFFF", 14, DIV)
               + f'<circle cx="102" cy="{y + 35}" r="20" fill="{PEACH}"/>' + t(102, y + 42, str(i + 1), 18, ACC, "bold", "middle")
               + t(140, y + 31, h, 18, PRI, "bold") + t(140, y + 56, d, 15, TXT))
b += group("solution", (812, 146, 404, 400),
           rect(812, 146, 404, 396, BG2) + t(840, 184, "Hướng giải quyết", 20, PRI, "bold")
           + skeleton(1014, 214, 0.78)
           + T(840, 486, "Khung xương 17 điểm khớp: gọn nhẹ, không phụ thuộc màu sắc, nền cảnh, giảm thông tin nhận dạng cá nhân", 15, TXT, width=350)[0])
page(3, "limitations", "content", "Giải pháp hiện có còn 5 hạn chế", b)

# ---------- P04 ----------
dirs = [("ST-GCN (Yan, 2018), CTR-GCN", "Đồ thị không gian–thời gian trên khung xương; kiểm chứng trên NTU RGB+D, mã nguồn mở", SKY),
        ("Mamba (Gu & Dao, 2023)", "Mô hình không gian trạng thái chọn lọc, độ phức tạp tuyến tính theo độ dài chuỗi", MINT),
        ("YOLO26-pose + ByteTrack", "Người + 17 khớp trong một lần suy luận, không cần NMS; theo vết ổn định khi độ tin cậy thấp", SAND)]
b = ""
for i, (h, d, c) in enumerate(dirs):
    y = 146 + i * 172
    b += group(f"related-{i+1}", (64, y, 560, 160),
               rect(64, y, 560, 156, c) + t(92, y + 44, h, 20, PRI, "bold") + T(92, y + 80, d, 16, TXT, width=500)[0])
gaps = ["Mamba trên khung xương hầu như chưa dùng cho phát hiện bất thường; ít công trình kết hợp CV – DL – XAI",
        "Phần lớn dừng ở nhãn nhị phân, thiếu mức độ rủi ro",
        "Thiếu so sánh hệ thống: tích chập thời gian, Transformer, Mamba",
        "Thiếu dữ liệu bối cảnh Việt Nam (hành lang, lớp học, KTX đông, che khuất)",
        "Kết quả mô hình học sâu khó giải thích"]
g = rect(656, 146, 560, 500, "#FFFFFF", 16, ACC) + icon("target", 684, 170, 36, ACC) + t(732, 198, "Khoảng trống nghiên cứu", 22, ACC, "bold")
for i, s in enumerate(gaps):
    tx, nl = T(708, 262 + i * 76, s, 16, TXT, width=480)
    g += f'<circle cx="690" cy="{256 + i * 76}" r="6" fill="{ACC}"/>' + tx
b += group("gaps", (656, 146, 560, 504), g)
page(4, "gaps", "content", "Khoảng trống: Mamba trên khung xương cho giám sát", b)

# ---------- P05 ----------
b = group("goal-main", (64, 140, 1152, 110),
          rect(64, 142, 1152, 104, PRI) + icon("target", 92, 172, 40, "#FFFFFF")
          + T(150, 182, "Mục tiêu tổng quát: đề xuất và đánh giá thuật toán phát hiện hành vi bất thường dựa trên chuỗi khung xương – trọng tâm Skeleton GCN + Mamba, có khả năng giải thích", 18, "#FFFFFF", "bold", width=1030)[0])
goals = [("database", "Dữ liệu", "4 lớp: bình thường, té ngã, bất động, xô xát · NTU RGB+D, UR Fall, Le2i + video tự quay", SKY),
         ("camera", "Tầng 1", "YOLO26 + ByteTrack + YOLO26-pose, chuẩn hóa khung xương; ID ổn định khi che khuất", MINT),
         ("brain", "Tầng 2 ★", "Skeleton GCN + Mamba (trọng tâm); so sánh ST-GCN, CTR-GCN, Transformer", PEACH),
         ("scale", "Tầng 3", "Hệ luật đặc trưng thủ công kiểm chứng chéo Tầng 2, giải thích lý do cảnh báo", SKY),
         ("chart-bar", "Đánh giá", "Độ chính xác, F1, số tham số, tốc độ suy luận; ablation Mamba và XAI", MINT)]
for i, (ic, h, d, c) in enumerate(goals):
    x = 64 + i * 234
    b += group(f"goal-{i+1}", (x, 276, 220, 380),
               rect(x, 278, 218, 372, c) + icon(ic, x + 24, 302, 40) + t(x + 24, 376, h, 22, PRI, "bold")
               + T(x + 24, 414, d, 16, TXT, width=176)[0])
page(5, "objectives", "content", "Mục tiêu: một thuật toán ba tầng, có thể giải thích", b)

# ---------- P06 ----------
ins = [("users", "Đối tượng", "Hành vi trong video giám sát: té ngã, nằm/bất động kéo dài, xô xát và bình thường (đi, đứng, ngồi, chạy chậm)"),
       ("database", "Dữ liệu", "NTU RGB+D, UR Fall, Le2i + video tự quay tại 02–03 khu vực trong trường (hành lang, phòng học/thư viện)"),
       ("brain", "Thiết bị & nội dung", "Camera + 01 máy tính có GPU; huấn luyện, đánh giá thuật toán ngoại tuyến")]
b = ""
for i, (ic, h, d) in enumerate(ins):
    y = 146 + i * 150
    b += group(f"in-{i+1}", (64, y, 720, 140),
               rect(64, y, 720, 136, MINT) + icon(ic, 92, y + 28, 40) + t(150, y + 56, h, 20, PRI, "bold")
               + T(150, y + 90, d, 16, TXT, width=600)[0])
outs = ["Hệ thống cảnh báo hoàn chỉnh (giao diện, gửi thông báo)", "Nhận dạng danh tính",
        "Hành vi khác: lảng vảng, xâm nhập vùng cấm, tụ tập đông, hút thuốc"]
g = rect(812, 146, 404, 436, "#FFFFFF", 16, DIV) + t(840, 190, "Ngoài phạm vi", 20, ACC, "bold") \
    + t(840, 218, "→ hướng phát triển sau đề tài", 14, TXT2)
for i, s in enumerate(outs):
    g += f'<line x1="840" y1="{262 + i * 96}" x2="1188" y2="{262 + i * 96}" stroke="{DIV}" stroke-width="1.5"/>' \
         + T(840, 296 + i * 96, s, 16, TXT, width=340)[0]
b += group("out", (812, 146, 404, 440), g)
b += group("scope-note", (64, 604, 1152, 60),
           t(64, 640, "Phạm vi được khoanh gọn để hoàn thành trong 6 tháng (09/2026 – 03/2027)", 18, PRI, "bold"))
page(6, "scope", "content", "Phạm vi được khoanh gọn để khả thi trong 6 tháng", b)

# ---------- P07 ----------
steps = [("VIDEO", "Camera / bộ dữ liệu", SAND, "camera"),
         ("TẦNG 1 · CV", "Camera + OpenCV + YOLO26 + Pose Estimation", SKY, "eye"),
         ("TẦNG 2 · DL ★", "Skeleton GCN + Mamba", PEACH, "brain"),
         ("TẦNG 3 · XAI", "Đánh giá rủi ro, hệ luật đặc trưng thủ công", MINT, "scale"),
         ("ĐẦU RA", "Bình thường · Nghi ngờ · Bất thường", BG2, "alert-triangle")]
b = ""
for i, (h, d, c, ic) in enumerate(steps):
    x = 64 + i * 236
    b += group(f"stage-{i+1}", (x, 170, 212, 250),
               rect(x, 176, 200, 236, c) + icon(ic, x + 80, 204, 40) + t(x + 100, 290, h, 17, PRI, "bold", "middle")
               + T(x + 100, 326, d, 15, TXT, anchor="middle", width=170)[0]
               + (f'<path d="M{x + 204} 294 L{x + 228} 294" stroke="{ACC2}" stroke-width="3" marker-end="url(#arr)"/>' if i < 4 else ""))
b = '<defs><marker id="arr" orient="auto" markerWidth="8" markerHeight="8" refX="4" refY="4"><polygon points="0,0 8,4 0,8" fill="#3BA7DD"/></marker></defs>' + b
b += group("formula", (64, 448, 1152, 210),
           rect(64, 452, 1152, 200, "#FFFFFF", 16, DIV)
           + t(640, 504, "Kết quả cuối cùng của thuật toán", 16, TXT2, "bold", "middle")
           + t(640, 560, "R(t) = α · P_DL(t) + β · P_XAI(t),   α + β = 1", 30, PRI, "bold", "middle")
           + t(640, 612, "P_DL: xác suất bất thường từ Tầng 2 · P_XAI: điểm kiểm chứng của hệ luật · bất thường khi R(t) vượt ngưỡng nhiều khung liên tiếp", 16, TXT, anchor="middle"))
page(7, "architecture", "content", "Kiến trúc đề xuất: ba tầng nối tiếp", b)

# ---------- P08 ----------
t1 = ["OpenCV đọc khung hình, đổi kích thước, cân bằng sáng", "YOLO26 phát hiện người (đối chứng YOLO11)", "ByteTrack gán ID ổn định",
      "YOLO26-pose trích 17 điểm khớp", "Chuẩn hóa hộp bao, nội suy khớp khuyết, lọc Kalman"]
g = rect(64, 146, 548, 508, SKY) + t(92, 186, "Tầng 1 – Computer Vision", 21, PRI, "bold")
for i, s in enumerate(t1):
    y = 222 + i * 82
    g += f'<circle cx="110" cy="{y + 22}" r="18" fill="#FFFFFF"/>' + t(110, y + 28, str(i + 1), 16, PRI, "bold", "middle") \
         + t(144, y + 28, s, 16, TXT)
g += t(92, 640, "Đầu ra: X ∈ R^(T×17×C), C = (x, y, độ tin cậy)", 15, PRI, "bold")
b = group("tier1", (64, 146, 548, 512), g)
b += group("handoff", (620, 360, 40, 60), f'<path d="M624 390 L654 390" stroke="{ACC2}" stroke-width="4" marker-end="url(#arr)"/>')
b = '<defs><marker id="arr" orient="auto" markerWidth="8" markerHeight="8" refX="4" refY="4"><polygon points="0,0 8,4 0,8" fill="#3BA7DD"/></marker></defs>' + b
t2 = [("GCN", "học quan hệ không gian giữa các khớp tại mỗi khung hình"),
      ("Mamba", "học phụ thuộc thời gian dài hạn, độ phức tạp tuyến tính O(T)"),
      ("Đầu ra", "xác suất các lớp hành vi + vector đặc trưng; đối chứng ST-GCN, CTR-GCN, Transformer"),
      ("Huấn luyện", "pre-train NTU RGB+D, UR Fall → fine-tune video tại trường")]
g = rect(668, 146, 548, 508, PEACH) + t(696, 186, "Tầng 2 – Skeleton GCN + Mamba ★", 21, PRI, "bold")
for i, (h, d) in enumerate(t2):
    y = 220 + i * 104
    g += rect(696, y, 492, 90, "#FFFFFF", 12) + t(716, y + 34, h, 17, ACC, "bold") + T(716, y + 62, d, 15, TXT, width=450)[0]
b += group("tier2", (668, 146, 548, 512), g)
page(8, "tiers_1_2", "content", "Từ video đến chuỗi khung xương, rồi đến hành vi", b)

# ---------- P09 ----------
rows = [("Té ngã", "Tâm khối hạ nhanh; góc thân tăng; tỉ lệ rộng/cao hộp bao > 1; sau đó bất động"),
        ("Nằm / bất động", "Tư thế nằm; tốc độ khớp ≈ 0 trong thời gian dài"),
        ("Xô xát / đánh nhau", "Hai người gần, vận tốc tay-chân lớn, hỗn loạn, tay duỗi về người khác")]
g = rect(64, 146, 1152, 46, PRI, 12) + t(92, 176, "Hành vi", 17, "#FFFFFF", "bold") + t(360, 176, "Đặc trưng nhận biết (luật XAI)", 17, "#FFFFFF", "bold")
for i, (h, d) in enumerate(rows):
    y = 200 + i * 70
    g += rect(64, y, 1152, 62, BG2 if i % 2 == 0 else "#FFFFFF", 10) + t(92, y + 38, h, 17, PRI, "bold") + t(360, y + 38, d, 16, TXT)
b = group("xai-table", (64, 146, 1152, 270), g)
fl = [("Luật và mô hình thống nhất", "→ cảnh báo kèm lý do", MINT), ("Không thống nhất", "→ hạ mức để giảm cảnh báo giả; ngưỡng luật hiệu chỉnh trên tập kiểm định", PEACH),
      ("Mức rủi ro", "Bình thường – Nghi ngờ – Bất thường; ví dụ: cảnh báo té ngã vì góc thân giảm đột ngột, vận tốc hông tăng cao", SKY)]
for i, (h, d, c) in enumerate(fl):
    x = 64 + i * 392
    b += group(f"rule-{i+1}", (x, 440, 368, 220),
               rect(x, 444, 368, 210, c) + t(x + 28, 492, h, 19, PRI, "bold") + T(x + 28, 532, d, 16, TXT, width=316)[0])
page(9, "xai", "content", "Mỗi cảnh báo đi kèm lý do", b)

# ---------- P10 ----------
meth = ["Design Science Research: xác định vấn đề → thiết kế → xây dựng → thử nghiệm, đánh giá → hiệu chỉnh",
        "So sánh YOLO26 vs YOLO11-pose; GCN + Mamba vs ST-GCN, CTR-GCN, Transformer; XAI vs XGBoost/RF/SVM; ablation",
        "Độ đo: mAP@0.5, Precision, Recall, F1, ma trận nhầm lẫn, ROC-AUC; số tham số, FLOPs, tốc độ, bộ nhớ",
        "Pre-train dữ liệu công khai → fine-tune video tại trường; chia dữ liệu theo người/kịch bản"]
g = rect(64, 146, 548, 508, BG2) + icon("list-check", 92, 170, 36) + t(140, 198, "Phương pháp", 21, PRI, "bold")
for i, s in enumerate(meth):
    g += f'<circle cx="100" cy="{258 + i * 96}" r="6" fill="{ACC2}"/>' + T(118, 264 + i * 96, s, 16, TXT, width=460)[0]
b = group("method", (64, 146, 548, 512), g)
ch = [("Che khuất, đông người", "ByteTrack, nội suy khớp, lọc Kalman"), ("Mất cân bằng dữ liệu", "Tăng cường khung xương, trọng số lớp, lấy mẫu lại"),
      ("Ánh sáng yếu, góc camera", "Dùng khung xương, chuẩn hóa hộp bao"), ("Báo động giả (cúi, đùa giỡn…)", "Lớp “gần giống bất thường”, thời gian bất động"),
      ("Mamba còn mới", "Kế thừa mã nguồn mở, thay dần tích chập thời gian"), ("Quyền riêng tư", "Chỉ lưu khung xương, phiếu đồng ý")]
g = t(640, 172, "Thách thức → hướng xử lý", 20, ACC, "bold")
for i, (h, d) in enumerate(ch):
    y = 190 + i * 77
    g += rect(640, y, 576, 70, "#FFFFFF", 12, DIV) + rect(640, y, 8, 70, ACC, 4) + t(664, y + 29, h, 16, PRI, "bold") + t(664, y + 55, d, 15, TXT)
b += group("challenges", (640, 146, 576, 512), g)
page(10, "method", "content", "Đánh giá chặt chẽ, rủi ro có phương án", b)

# ---------- P11 ----------
crit = ["Độ chính xác", "Độc lập nền, ánh sáng", "Chi phí tính toán", "Khả năng giải thích", "Rủi ro riêng tư"]
cols = [("Thủ công / trừ nền", ["Thấp", "Kém", "Thấp", "Cao, thô", "Cao"]), ("Học sâu RGB", ["Cao", "Trung bình", "Cao", "Thấp", "Cao"]),
        ("Đề xuất (kỳ vọng)", ["Cao", "Tốt", "Trung bình", "Cao", "Thấp"])]
g = rect(64, 146, 700, 46, PRI, 12) + t(84, 176, "Tiêu chí", 16, "#FFFFFF", "bold")
for j, (h, _) in enumerate(cols):
    g += t(380 + j * 128, 176, h if j < 2 else "Đề xuất", 15, "#FFFFFF", "bold", "middle")
g += rect(572, 196, 128, 340, PEACH, 10)
for i, c in enumerate(crit):
    y = 196 + i * 68
    g += f'<line x1="64" y1="{y + 66}" x2="764" y2="{y + 66}" stroke="{DIV}" stroke-width="1"/>' + t(84, y + 42, c, 16, PRI, "bold")
    for j, (_, v) in enumerate(cols):
        g += t(380 + j * 128, y + 42, v[i], 16, ACC if j == 2 else TXT, "bold" if j == 2 else "normal", "middle")
g += t(64, 572, "Theo Bảng 1 đề cương; cột đề xuất là kỳ vọng, sẽ kiểm chứng bằng thực nghiệm", 14, TXT2)
b = group("compare-table", (64, 146, 700, 440), g)
nov = [("brain", "Mô hình Skeleton GCN + Mamba cho phát hiện hành vi bất thường"), ("route", "Quy trình 3 tầng CV → DL → XAI, thay thế độc lập"),
       ("scale", "XAI bằng đặc trưng vật lý, giải thích mà không làm chậm"), ("shield-lock", "Riêng tư theo thiết kế: không lưu video thô"),
       ("chart-bar", "So sánh có hệ thống + ablation Mamba, XAI")]
for i, (ic, s) in enumerate(nov):
    y = 146 + i * 102
    b += group(f"novelty-{i+1}", (792, y, 424, 96),
               rect(792, y, 424, 92, MINT if i % 2 == 0 else SKY) + icon(ic, 814, y + 26, 40) + T(870, y + 40, s, 16, TXT, "bold", width=320)[0])
page(11, "novelty", "content", "Tính mới dự kiến của đề tài", b)

# ---------- P12 ----------
ms = [("09/2026", "Khảo sát tài liệu, thực trạng; xin phép quay dữ liệu; đặc tả yêu cầu", "Đinh Thị Thu Trang"),
      ("10–11/2026", "Dữ liệu; Tầng 1; pre-train ST-GCN, CTR-GCN, GCN + Mamba", "Lữ Thành Đạt"),
      ("12/2026", "Fine-tune GCN + Mamba; Tầng 3 XAI; so sánh, ablation", "Đinh Thị Thu Trang"),
      ("01/2027", "Tối ưu mô hình, ablation, phân tích lỗi", "Trịnh Phan Anh Khoa"),
      ("02/2027", "Đánh giá trên video tại trường; hiệu chỉnh ngưỡng XAI", "Nguyễn Phạm Đại Phúc"),
      ("03/2027", "Báo cáo tổng kết, slide, video minh họa (demo); nghiệm thu", "Đinh Thị Thu Trang")]
b = ""
for i, (d, w, who) in enumerate(ms):
    x = 64 + i * 192
    last = i == 5
    c = ACC if last else [ACC2, PRI][i % 2]
    b += group(f"ms-{i+1}", (x, 150, 192, 440),
               f'<line x1="{x}" y1="300" x2="{x + 192}" y2="300" stroke="{DIV}" stroke-width="6"/>'
               + t(x + 90, 250, d, 20, c, "bold", "middle")
               + f'<circle cx="{x + 90}" cy="300" r="{18 if last else 12}" fill="{c}"/>'
               + rect(x, 336, 180, 230, PEACH if last else "#FFFFFF", 14, ACC if last else DIV)
               + T(x + 16, 374, w, 16, TXT, "bold" if last else "normal", width=150)[0]
               + t(x + 16, 528, "Chủ trì:", 13, c, "bold") + t(x + 16, 548, who, 13, c, "bold")
               + (pill(x + 30, 170, "Mốc demo") if last else ""))
b += group("plan-note", (64, 600, 1152, 60), t(64, 636, "Kết quả, số liệu sẽ được báo cáo khi demo tháng 3/2027", 18, PRI, "bold"))
page(12, "timeline", "content", "Lộ trình 6 tháng, demo vào tháng 3/2027", b)

# ---------- P13 ----------
prods = ["Thuật toán Skeleton GCN + Mamba (sản phẩm chính) + kết quả so sánh mô hình cơ sở", "Bộ dữ liệu khung xương có nhãn + quy trình thu thập, gán nhãn, ẩn danh hóa",
         "Mô hình đã huấn luyện, hệ luật XAI, mã nguồn, tài liệu hướng dẫn", "Báo cáo tổng kết, slide, video minh họa kết quả (03/2027)"]
g = rect(64, 146, 560, 380, MINT) + t(92, 190, "Sản phẩm dự kiến", 21, PRI, "bold") + pill(330, 170, "DỰ KIẾN")
for i, s in enumerate(prods):
    g += f'<circle cx="100" cy="{240 + i * 70}" r="6" fill="{ACC}"/>' + T(118, 246 + i * 70, s, 16, TXT, width=480)[0]
b = group("products", (64, 146, 560, 384), g)
apps = [("school", "Hành lang, giảng đường, thư viện, KTX, bãi xe"), ("building-hospital", "Người cao tuổi, bệnh viện, nhà dưỡng lão"), ("camera", "Tích hợp camera sẵn có + 1 máy xử lý chung")]
g = rect(656, 146, 560, 380, SKY) + t(684, 190, "Ứng dụng tiềm năng", 21, PRI, "bold")
for i, (ic, s) in enumerate(apps):
    g += icon(ic, 684, 222 + i * 92, 40) + t(740, 250 + i * 92, s, 17, TXT)
g += t(684, 504, "Kinh phí: 4.990.000 đồng", 17, PRI, "bold")
b += group("apps", (656, 146, 560, 384), g)
b += group("thanks", (64, 552, 1152, 110),
           rect(64, 556, 1152, 104, PRI) + t(640, 604, "Kính mong Hội đồng góp ý cho đề cương", 28, "#FFFFFF", "bold", "middle")
           + t(640, 640, "Nhóm: Thu Trang · Thành Đạt · Đại Phúc · Anh Khoa  —  Xin chân thành cảm ơn!", 16, "#FFFFFF", anchor="middle"))
page(13, "closing", "ending", "Sản phẩm dự kiến & mong nhận góp ý", b)
print("ok")
