# 01_cover
Kính thưa Hội đồng, nhóm em xin trình bày đề cương đề tài "Nghiên cứu ứng dụng trí tuệ nhân tạo trong phát hiện hành vi bất thường", dưới sự hướng dẫn của TS. Huỳnh Nguyễn Thành Luân. Đây là đề cương ở giai đoạn đề xuất: nhóm trình bày ý tưởng, phương pháp và kế hoạch; sản phẩm sẽ được hoàn thiện và demo vào tháng 3 năm 2027.

---

# 02_urgency
Camera giám sát hiện có ở khắp nơi, nhưng người trực chỉ duy trì sự tập trung tốt trong khoảng hai mươi phút và thường phải theo dõi hàng chục màn hình. Vì vậy camera chủ yếu được dùng để xem lại sau sự cố. Những hành vi như té ngã, bất động kéo dài hay xô xát cần được phát hiện sớm. Hướng này phù hợp Nghị quyết 57 và phải tuân thủ Luật Bảo vệ dữ liệu cá nhân 2025.

---

# 03_limitations
Các giải pháp hiện có còn năm hạn chế chính: trừ nền dễ báo động giả; học sâu trên video RGB tốn tài nguyên; nhiều hệ thống chỉ biết có người; kết quả chỉ là nhãn nhị phân; và việc lưu video thô gây rủi ro riêng tư. Nhóm đề xuất biểu diễn con người bằng khung xương 17 điểm khớp, vừa gọn nhẹ vừa giảm thông tin nhận dạng.

---

# 04_gaps
Về tổng quan, các mô hình đồ thị như ST-GCN, CTR-GCN đã được kiểm chứng; Mamba là kiến trúc mới có độ phức tạp tuyến tính; YOLO26-pose kết hợp ByteTrack cho phép trích khung xương thời gian thực. Tuy nhiên, Mamba trên khung xương chưa được khai thác cho phát hiện bất thường trong giám sát, thiếu mức độ rủi ro, thiếu dữ liệu bối cảnh Việt Nam và kết quả khó giải thích. Đây là khoảng trống đề tài hướng tới.

---

# 05_objectives
Mục tiêu tổng quát là đề xuất và đánh giá một thuật toán ba tầng, trọng tâm là Skeleton GCN kết hợp Mamba, có khả năng giải thích. Cụ thể, nhóm sẽ xây dựng dữ liệu bốn lớp, hoàn thiện tầng thị giác máy tính, mô hình học sâu, hệ luật giải thích và đánh giá bằng các độ đo cùng thí nghiệm ablation.

---

# 06_scope
Phạm vi được khoanh gọn: đối tượng là ba hành vi bất thường và hành vi bình thường; dữ liệu gồm bộ công khai và video tự quay tại hai đến ba khu vực trong trường, được đơn vị quản lý đồng ý; thiết bị là camera và một máy GPU. Hệ thống cảnh báo hoàn chỉnh, nhận dạng danh tính và các hành vi khác nằm ngoài phạm vi, là hướng phát triển sau.

---

# 07_architecture
Đây là kiến trúc đề xuất. Video đi qua tầng một để phát hiện, theo vết người và trích 17 điểm khớp; tầng hai dùng Skeleton GCN cùng Mamba để nhận diện hành vi; tầng ba là hệ luật giải thích. Kết luận cuối dự kiến là điểm rủi ro R của t, tổ hợp có trọng số giữa xác suất của mô hình và của hệ luật; bất thường khi R vượt ngưỡng trong nhiều khung hình liên tiếp.

---

# 08_tiers_1_2
Tầng một gồm năm bước: đọc khung hình, phát hiện người bằng YOLO26, gán ID bằng ByteTrack, trích khung xương, rồi chuẩn hóa và lọc Kalman. Đầu ra là chuỗi khung xương đưa vào tầng hai. Ở tầng hai, GCN học quan hệ không gian giữa các khớp, Mamba học phụ thuộc thời gian dài hạn. Nhóm sẽ so sánh với ST-GCN, CTR-GCN, Transformer và huấn luyện theo hướng pre-train rồi fine-tune.

---

# 09_xai
Tầng ba giúp mỗi cảnh báo có lý do. Té ngã được nhận biết qua tâm khối hạ nhanh và góc thân tăng; bất động qua tốc độ khớp gần bằng không kéo dài; xô xát qua hai người ở gần và vận tốc tay chân lớn. Khi luật và mô hình thống nhất, hệ thống cảnh báo kèm lý do; khi không thống nhất thì hạ mức để giảm báo động giả.

---

# 10_method
Đề tài theo phương pháp nghiên cứu khoa học thiết kế, so sánh mô hình và thí nghiệm ablation. Các độ đo dự kiến gồm Precision, Recall, F1, ROC-AUC, số tham số, FLOPs và FPS; dữ liệu chia theo người để tránh đánh giá lạc quan. Sáu thách thức kỹ thuật, từ che khuất, mất cân bằng dữ liệu đến quyền riêng tư, đều đã có hướng xử lý tương ứng.

---

# 11_novelty
So với phương pháp thủ công và học sâu trên RGB, hướng đề xuất kỳ vọng cân bằng tốt hơn giữa độ chính xác, chi phí, khả năng giải thích và quyền riêng tư; đây là đánh giá định tính và sẽ được kiểm chứng. Đóng góp dự kiến gồm mô hình Skeleton GCN cùng Mamba, quy trình ba tầng, cơ chế giải thích bằng đặc trưng vật lý và thiết kế bảo vệ riêng tư.

---

# 12_timeline
Lộ trình kéo dài sáu tháng: tháng 9 khảo sát; tháng 10 và 11 xây dựng dữ liệu và tầng một; tháng 12 huấn luyện mô hình và hệ luật; tháng 1 tối ưu và ablation; tháng 2 đánh giá tại trường; và tháng 3 năm 2027 viết báo cáo tổng kết, trình bày video minh họa kết quả và nghiệm thu. Kết quả và số liệu cụ thể sẽ được báo cáo tại buổi demo.

---

# 13_closing
Sản phẩm dự kiến gồm thuật toán và kết quả so sánh, bộ dữ liệu khung xương, mô hình cùng hệ luật và mã nguồn, báo cáo và video demo. Ứng dụng tiềm năng ở trường học, bệnh viện, nhà dưỡng lão. Kinh phí đề xuất 4.990.000 đồng. Nhóm kính mong Hội đồng góp ý để hoàn thiện đề cương. Xin chân thành cảm ơn.
