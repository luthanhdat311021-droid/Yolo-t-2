<!-- ppt-master-schema: spec-lock/v1 -->
# Execution Lock

## canvas
- viewBox: 0 0 1280 720
- format: PPT 16:9

## communication
- primary_language: vi-VN
- audience: Hội đồng xét duyệt đề cương NCKH sinh viên – Viện Công nghệ số, ĐH Thủ Dầu Một
- objective: Trình bày đề xuất nghiên cứu (chưa có kết quả) để hội đồng hiểu kiến trúc 3 tầng, phương pháp, tiến độ và phê duyệt đề cương
- core_message: Đề xuất Skeleton GCN + Mamba kết hợp hệ luật XAI để phát hiện hành vi bất thường; sản phẩm demo vào tháng 3/2027
- consumption_mode: balanced

## mode
- mode: custom
- mode_references: pyramid
- mode_behavior: Mỗi trang mở bằng tiêu đề nhận định rồi đưa căn cứ; trang cuối chốt kế hoạch và lời mời góp ý; mọi kết quả viết ở dạng dự kiến.

## visual_style
- visual_style: custom
- visual_style_references: soft-rounded
- visual_style_behavior: Nền kem sáng, thẻ bo góc 16 px nền pastel nhạt viền mảnh, nhiều khoảng trắng, sơ đồ và khung xương vẽ native, nhãn Dự kiến dạng viên thuốc cam đào, logo trường cố định ở góc.

## colors
- background: #FBFAF5
- secondary_bg: #EEF5FB
- primary: #2E3E8C
- accent: #E98A62
- secondary_accent: #3BA7DD
- body_text: #34434A
- secondary_text: #6B7A80
- divider: #D9E2E8

## typography
- font_family: Arial, sans-serif
- title_family: Arial, sans-serif
- body_family: Arial, sans-serif
- body: 18
- title: 34
- subtitle: 22
- annotation: 14

## icons
- library: tabler-outline
- stroke_width: 2
- inventory: tabler-outline/alert-triangle, tabler-outline/eye, tabler-outline/camera, tabler-outline/shield-lock, tabler-outline/brain, tabler-outline/clock, tabler-outline/users, tabler-outline/target, tabler-outline/database, tabler-outline/chart-bar, tabler-outline/bulb, tabler-outline/list-check, tabler-outline/calendar, tabler-outline/presentation, tabler-outline/school, tabler-outline/building-hospital, tabler-outline/scale, tabler-outline/route

## images
- logo: images/tdmu_logo.png | source=user | crop=no-crop

## page_rhythm
- P01: anchor
- P02: breathing
- P03: dense
- P04: dense
- P05: dense
- P06: breathing
- P07: anchor
- P08: dense
- P09: dense
- P10: dense
- P11: dense
- P12: anchor
- P13: anchor

## pptx_structure
- mode: flat

## forbidden
- `mask`, `<style>`, `class`, external CSS, `<foreignObject>`, `textPath`, `@font-face`, `<animate*>`, `<set>`, `<script>` / event attributes, `<iframe>`
- HTML named entities in text; write typography as raw Unicode and escape XML reserved characters
