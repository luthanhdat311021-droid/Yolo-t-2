<!-- ppt-master-schema: design-spec/v1 -->
# Bảo vệ đề cương NCKH – Phát hiện hành vi bất thường - Design Spec

## I. Project Information

| Item | Value |
| --- | --- |
| Project Name | bao_ve_de_cuong_nckh |
| Canvas Format | PPT 16:9 (1280 × 720) |
| Page Count | 13 |
| Primary Language | vi-VN |
| Target Audience | Hội đồng xét duyệt đề cương NCKH sinh viên – Viện Công nghệ số, Trường ĐH Thủ Dầu Một (giảng viên chuyên môn CNTT/AI) |
| Communication Intent | Trình bày ý tưởng và kế hoạch nghiên cứu ở giai đoạn đề xuất (chưa có kết quả): vì sao cần, làm gì, làm thế nào, khả thi ra sao, để hội đồng góp ý và phê duyệt |
| Desired Audience Outcome | Hội đồng hiểu rõ bài toán, kiến trúc 3 tầng dự kiến (CV → Skeleton GCN + Mamba → XAI), phương pháp đánh giá và tiến độ; tin rằng đề tài khả thi trong 6 tháng và phê duyệt đề cương |
| Core Message / Ask / Action | Đây là đề xuất nghiên cứu: kết hợp Skeleton GCN + Mamba với hệ luật XAI để phát hiện hành vi bất thường nhẹ, chính xác, giải thích được và bảo vệ riêng tư; sản phẩm sẽ được demo vào tháng 3/2027 |
| Delivery Context | Thuyết trình trực tiếp trước hội đồng khoảng 10–15 phút, 13 slide, có người nói; tránh trình bày như đã có kết quả |
| Artifact Afterlife | Lưu kèm hồ sơ đề cương; làm nền cho slide nghiệm thu và demo tháng 3/2027 |
| Reading Mode | balanced |
| Content Strategy | Mọi sản phẩm, kết quả, số liệu đều ghi là 'dự kiến'; không dùng ảnh minh họa giống hệ thống đã chạy thật; giữ tông màu sáng, logo trường, ảnh nhóm 1 nữ 3 nam |
| Design Style | Direction A "Đề xuất rõ ràng" — conclusion-first proposal on a light cream field with soft rounded cards and native diagrams |
| AI Image Acquisition Path | not applicable (no AI images; no image backend available — group photo replaced by native team block, disclosed to user) |
| Generation Mode | continuous |
| Spec Refinement | disabled |
| Speaker Notes | enabled — final Stage-2 proactive policy |
| Custom Animations | disabled — final Stage-2 proactive policy |
| Narration Audio | disabled — final Stage-2 proactive policy |
| Created Date | 2026-12-13 |

## II. Canvas Specification

| Property | Value |
| --- | --- |
| Format | PPT 16:9 |
| Dimensions | 1280 × 720 |
| viewBox | `0 0 1280 720` |
| Margins | 64 px left/right, 48 px top/bottom |
| Content Area | x 64–1216, y 48–672 |

## III. Visual Theme

### Theme Style

- **Mode**: custom
- **Mode References**: pyramid
- **Mode Behavior**: Mỗi trang mở bằng một tiêu đề dạng nhận định rồi đưa căn cứ; hai trang cuối chốt kế hoạch và lời mời góp ý. Mọi kết quả viết ở thì tương lai, gắn nhãn "Dự kiến".
- **Visual style**: custom
- **Visual Style References**: soft-rounded
- **Visual Style Behavior**: Nền kem sáng, thẻ bo góc 16 px với nền pastel nhạt và viền mảnh, nhiều khoảng trắng; sơ đồ khối và khung xương vẽ bằng hình native; nhãn "Dự kiến" dạng viên thuốc cam đào; logo trường cố định ở góc.
- **Theme**: Học thuật sáng, thân thiện, mang màu nhận diện ĐH Thủ Dầu Một
- **Tone**: Tự tin nhưng khiêm tốn — đề xuất, không khẳng định kết quả

### Color Scheme

| Role | HEX | Purpose |
| --- | --- | --- |
| Background | #FBFAF5 | Nền trang |
| Secondary background | #EEF5FB | Nền thẻ, vùng phụ |
| Primary | #2E3E8C | Tiêu đề, khối nhấn chính (màu logo) |
| Accent | #E98A62 | Nhãn "Dự kiến", điểm nhấn |
| Secondary accent | #3BA7DD | Mũi tên, đường nối, khối phụ |
| Body text | #34434A | Chữ nội dung |
| Secondary text | #6B7A80 | Chú thích, chân trang |
| Divider | #D9E2E8 | Viền, đường kẻ |

## IV. Typography System

### Font Plan

| Role | Character (Reference) | Primary | English if non-English | Fallback tail |
| --- | --- | --- | --- | --- |
| Title | geometric sans, bold | Arial | Arial | sans-serif |
| Body | neutral sans | Arial | Arial | sans-serif |

- **Title stack**: Arial, sans-serif
- **Body stack**: Arial, sans-serif

### Font Size Hierarchy

| Purpose | Anchor Size (px) |
| --- | ---: |
| Body | 18 |
| Title | 34 |
| Subtitle | 22 |
| Annotation | 14 |

## V. Layout Principles

### Deck-wide Direction

- **Hierarchy direction**: Tiêu đề nhận định trên cùng bên trái → khối nội dung chính → chú thích/nhãn dự kiến
- **Composition tendency**: Thẻ bo góc theo lưới 2–4 cột, sơ đồ luồng ngang cho kiến trúc và tiến độ
- **Cross-page continuity**: Logo trường góc trên phải, thanh nhấn cam ngắn trên tiêu đề, chân trang tên đề tài + số trang
- **Spacing posture**: Thoáng; trang kiến trúc và tiến độ dày hơn
- **Spacing anchors**: lề 64 px; khoảng cách khối 24 px; gutter cột 24 px; bo góc 16 px; giãn dòng 1.4

## VI. Icon Usage Specification

- **Primary bundled library**: tabler-outline
- **Stroke Width**: 2

| Icon Path | Suitable Scenarios |
| --- | --- |
| icons/tabler-outline/alert-triangle.svg | |
| icons/tabler-outline/eye.svg | |
| icons/tabler-outline/camera.svg | |
| icons/tabler-outline/shield-lock.svg | |
| icons/tabler-outline/brain.svg | |
| icons/tabler-outline/clock.svg | |
| icons/tabler-outline/users.svg | |
| icons/tabler-outline/target.svg | |
| icons/tabler-outline/database.svg | |
| icons/tabler-outline/chart-bar.svg | |
| icons/tabler-outline/bulb.svg | |
| icons/tabler-outline/list-check.svg | |
| icons/tabler-outline/calendar.svg | |
| icons/tabler-outline/presentation.svg | |
| icons/tabler-outline/school.svg | |
| icons/tabler-outline/building-hospital.svg | |
| icons/tabler-outline/scale.svg | |
| icons/tabler-outline/route.svg | |

## VIII. Image Resource List

| Filename | Dimensions | Ratio | Purpose | Type | Image pattern | Crop Policy | Acquire Via | Status | Reference | text_policy | page_role |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tdmu_logo.png | 430x161 | 2.67 | Logo Trường ĐH Thủ Dầu Một | Logo | Lớn trên bìa, nhỏ ở góc trên phải các trang nội dung | no-crop | user | Existing | Trích từ file đề cương Word | contains-text | brand |

## IX. Content Outline

### Part 1: Mở đầu

#### Slide 01 - Bìa

- **Audience move**: chưa biết đề tài → biết tên đề tài, nhóm, GVHD và đây là đề cương đề xuất
- **Relationships**: none
- **Title**: Nghiên cứu ứng dụng trí tuệ nhân tạo trong phát hiện hành vi bất thường
- **Core message**: Đề cương đề xuất NCKH 2026–2027
- **Content**: Phụ đề "Skeleton GCN + Mamba kết hợp AI giải thích được (XAI)" · nhãn "ĐỀ CƯƠNG ĐỀ XUẤT" · GVHD TS. Huỳnh Nguyễn Thành Luân · Nhóm: Đinh Thị Thu Trang (nhóm trưởng), Lữ Thành Đạt, Nguyễn Phạm Đại Phúc, Trịnh Phan Anh Khoa · 09/2026–03/2027 · logo trường lớn
- **Cover impact**: tên đề tài lớn + nhãn "Đề cương đề xuất" và minh họa khung xương 17 điểm vẽ native

#### Slide 02 - Tính cấp thiết

- **Audience move**: biết camera có ở khắp nơi → thấy giám sát thủ công bỏ sót sự cố
- **Relationships**: ba thực trạng song song dẫn tới một nhu cầu
- **Title**: Camera có ở khắp nơi, nhưng sự cố vẫn bị bỏ sót
- **Core message**: Cần phát hiện sớm thay vì chỉ xem lại
- **Content**: ~20 phút: sau đó người trực giảm khả năng phát hiện (Green, 1999) · Hàng chục màn hình/người · Camera chủ yếu để xem lại · Té ngã, bất động, xô xát cần phát hiện sớm · NQ 57-NQ/TW và Luật BVDLCN 2025

#### Slide 03 - Hạn chế giải pháp hiện có

- **Audience move**: nghĩ AI camera đã giải quyết → thấy 5 khoảng hạn chế cụ thể
- **Relationships**: năm hạn chế song song → một hướng giải quyết
- **Title**: Giải pháp hiện có còn 5 hạn chế
- **Core message**: Khung xương 17 điểm là hướng giải quyết gọn và riêng tư
- **Content**: Trừ nền: nhạy sáng, báo giả / Học sâu RGB: nặng, khó thời gian thực / Chỉ phát hiện "có người" / Nhãn nhị phân, không có mức rủi ro / Lưu video thô: rủi ro riêng tư · Hướng giải quyết: khung xương 17 điểm

#### Slide 04 - Tổng quan & khoảng trống

- **Audience move**: biết các hướng nghiên cứu → thấy chỗ trống đề tài lấp vào
- **Relationships**: ba hướng nghiên cứu hiện có (contrast) → khoảng trống
- **Title**: Khoảng trống: Mamba trên khung xương cho giám sát
- **Core message**: Đề tài lấp khoảng trống ở quy mô sinh viên
- **Content**: ST-GCN/CTR-GCN · Mamba (2023) tuyến tính · YOLO26-pose + ByteTrack · Khoảng trống: Mamba chưa dùng cho phát hiện bất thường; thiếu mức rủi ro; thiếu dữ liệu Việt Nam; khó giải thích

### Part 2: Đề xuất

#### Slide 05 - Mục tiêu

- **Audience move**: biết vấn đề → biết đề tài cam kết làm gì
- **Relationships**: mục tiêu tổng quát (parent) → 5 mục tiêu cụ thể (membership)
- **Title**: Mục tiêu: một thuật toán ba tầng, có thể giải thích
- **Core message**: Trọng tâm là Skeleton GCN + Mamba
- **Content**: Tổng quát · Dữ liệu 4 lớp · Tầng 1 · Tầng 2 (trọng tâm) · Tầng 3 XAI · Đánh giá + ablation

#### Slide 06 - Đối tượng & phạm vi

- **Audience move**: lo đề tài quá rộng → thấy phạm vi được khoanh rõ
- **Relationships**: trong phạm vi vs ngoài phạm vi (contrast)
- **Title**: Phạm vi được khoanh gọn để khả thi trong 6 tháng
- **Content**: Đối tượng: té ngã, bất động kéo dài, xô xát + hành vi bình thường · Dữ liệu công khai + video tự quay 02–03 khu vực trường · 01 máy GPU · Ngoài phạm vi: hệ thống cảnh báo hoàn chỉnh, nhận dạng danh tính, hành vi khác

#### Slide 07 - Kiến trúc 3 tầng

- **Audience move**: nghe các thành phần rời → thấy một luồng thống nhất
- **Relationships**: order: Video → Tầng 1 → Tầng 2 → Tầng 3 → mức rủi ro
- **Title**: Kiến trúc đề xuất: ba tầng nối tiếp
- **Core message**: R(t) = α·P_DL(t) + β·P_XAI(t)
- **Content**: Tầng 1 CV: YOLO26 + ByteTrack + pose 17 khớp · Tầng 2 DL: Skeleton GCN + Mamba · Tầng 3 XAI: hệ luật đặc trưng thủ công · Đầu ra: Bình thường / Nghi ngờ / Bất thường
- **Mathematical content**: R(t) = \alpha P_{DL}(t) + \beta P_{XAI}(t),\ \alpha + \beta = 1

#### Slide 08 - Tầng 1 & Tầng 2

- **Audience move**: biết khối tổng → hiểu bên trong hai tầng đầu
- **Relationships**: Tầng 1 order (các bước) → đầu ra là đầu vào Tầng 2
- **Title**: Từ video đến chuỗi khung xương, rồi đến hành vi
- **Content**: Tầng 1: OpenCV → YOLO26 → ByteTrack → pose 17 khớp → chuẩn hóa, Kalman · Tầng 2: GCN (không gian) + Mamba (thời gian, O(T)) · Đối chứng ST-GCN, CTR-GCN, Transformer · Pre-train công khai → fine-tune video trường

#### Slide 09 - Tầng 3 XAI

- **Audience move**: lo mô hình hộp đen → thấy cảnh báo có lý do
- **Relationships**: ba hành vi ↔ đặc trưng (mapping); thống nhất vs không thống nhất (contrast)
- **Title**: Mỗi cảnh báo đi kèm lý do
- **Content**: Té ngã: tâm khối hạ nhanh, góc thân tăng / Bất động: tốc độ khớp ≈ 0 kéo dài / Xô xát: hai người gần, tay-chân nhanh · Thống nhất → cảnh báo kèm lý do; không thống nhất → hạ mức · Ví dụ giải thích
- **Visualization**: bảng 3 dòng hành vi–đặc trưng; xai-table; Native-ready xai-table=no

#### Slide 10 - Phương pháp & thách thức

- **Audience move**: nghi ngờ tính khả thi → thấy phương pháp đánh giá và cách xử lý rủi ro
- **Relationships**: thách thức ↔ hướng xử lý (pairs)
- **Title**: Đánh giá chặt chẽ, rủi ro có phương án
- **Content**: Design Science Research · So sánh + ablation · Độ đo dự kiến: F1, ROC-AUC, FLOPs, FPS · Chia dữ liệu theo người · 4 thách thức → hướng xử lý

#### Slide 11 - Tính mới

- **Audience move**: chưa rõ điểm khác → thấy 4 đóng góp dự kiến
- **Relationships**: ba hướng tiếp cận contrast trên 5 tiêu chí
- **Title**: Tính mới dự kiến của đề tài
- **Content**: So sánh Thủ công / RGB / Đề xuất trên 5 tiêu chí (đánh giá định tính, kỳ vọng) · 4 đóng góp
- **Visualization**: bảng so sánh định tính; compare-table; Native-ready compare-table=no

### Part 3: Kế hoạch

#### Slide 12 - Tiến độ

- **Audience move**: chưa biết lịch → thấy 6 mốc và demo tháng 3/2027
- **Relationships**: order theo thời gian 09/2026 → 03/2027
- **Title**: Lộ trình 6 tháng, demo vào tháng 3/2027
- **Content**: 09/2026 khảo sát (Thu Trang) · 10–11/2026 dữ liệu, Tầng 1, pre-train (Thành Đạt) · 12/2026 fine-tune, Tầng 3 (Thu Trang) · 01/2027 tối ưu, ablation (Anh Khoa) · 02/2027 đánh giá tại trường (Đại Phúc) · 03/2027 demo + nghiệm thu (Thu Trang)

#### Slide 13 - Sản phẩm dự kiến & lời cảm ơn

- **Audience move**: hiểu kế hoạch → sẵn sàng góp ý và phê duyệt
- **Relationships**: sản phẩm dự kiến (membership) → ứng dụng tiềm năng
- **Title**: Sản phẩm dự kiến & mong nhận góp ý
- **Content**: Sản phẩm dự kiến: thuật toán, bộ dữ liệu khung xương, mô hình + hệ luật XAI + mã nguồn, báo cáo + video demo (03/2027) · Ứng dụng tiềm năng · Kinh phí 4.990.000 đ · Nhóm 4 thành viên · Cảm ơn hội đồng
- **Closing impact**: "Kính mong Hội đồng góp ý" + mốc demo 03/2027

## X. Speaker Notes Requirements

- **Generation**: enabled
- **Filename**: match each SVG filename under `notes/`
- **Content**: Lời thuyết trình tiếng Việt cho từng slide, dựa trên đề cương; mọi kết quả nói ở dạng dự kiến
- **Total duration**: 12 phút
- **Notes style**: formal, tự nhiên
- **Presentation purpose**: Trình bày đề xuất nghiên cứu để hội đồng góp ý và phê duyệt
