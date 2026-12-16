![https://tdmu.edu.vn/hinh/thuvien/hinhanh/Untitled\-1(8).jpg](De\_cuong\_NCKH\_sua\_theo\_gop\_y\_thay\_files/image\_001.jpeg)

__TRƯỜNG ĐẠI HỌC THỦ DẦU MỘT__

__VIỆN CÔNG NGHỆ SỐ__

__THUYẾT MINH ĐỀ CƯƠNG__

__ĐỀ TÀI NGHIÊN CỨU KHOA HỌC CỦA SINH VIÊN __

__ NĂM HỌC 2026\-2027__

Thành phố Hồ Chí Minh, Tháng  11  năm  2026

__SV/ Nhóm SV:                  Đinh Thị Thu Trang __

__					Lữ Thành Đạt __

__					Nguyễn Phạm Đại Phúc __

__					Trịnh Phan Anh Khoa __

                  

__           GVHD: TS. Huỳnh Nguyễn Thành Luân __

__GVHD__: 

__NGHIÊN CỨU ỨNG DỤNG TRÍ TUỆ NHÂN TẠO TRONG PHÁT HIỆN HÀNH VI BẤT THƯỜNG__

UBND THÀNH PHỐ HỒ CHÍ MINH

__TRƯỜNG ĐẠI HỌC THỦ DẦU MỘT__

__THUYẾT MINH ĐỀ TÀI__

__NGHIÊN CỨU KHOA HỌC SINH VIÊN__

__Năm học 2026 \- 2027__

__1. Tên đề tài:__

Nghiên cứu ứng dụng trí tuệ nhân tạo trong phát hiện hành vi bất thường

__2. Loại hình nghiên cứu:__

☐ Cơ bản          ☒ Ứng dụng          ☐ Triển khai

__3. Lĩnh vực nghiên cứu:__

☐ Khoa học Xã hội và Nhân văn     ☒ Khoa học Kỹ thuật và Công nghệ  
☐ Kinh tế     ☐ Khoa học Tự nhiên     ☐ Khoa học Giáo dục

__4. Thời gian thực hiện: 6 tháng__

Từ tháng 9 năm 2026 đến tháng 3 năm 2027

__5. Đơn vị quản lý về chuyên môn:__

Đơn vị: Viện Công nghệ số          Chương trình đào tạo: Công nghệ thông tin

__6. Nhóm sinh viên thực hiện đề tài:__

Các thành viên tham gia đề tài (không quá 05 sinh viên):

| TT | Họ và tên | MSSV | Lớp | Ghi chú |
| --- | --- | --- | --- | --- |
| 1 | Đinh Thị Thu Trang | 2424801030106 | D24KTPM01 | Nhóm trưởng |
| 2 | Lữ Thành Đạt | 2424801030085 | D24KTPM01 | Thành viên |
| 3 | Nguyễn Phạm Đại Phúc | 2424801030008 | D24KTPM01 | Thành viên |
| 4 | Trịnh Phan Anh Khoa | 2424802010371 | D24CNTT01 | Thành viên |

Thông tin SV chịu trách nhiệm chính:

Họ và tên: Đinh Thị Thu Trang

SĐT: 0376782475

Email: 2424801030106@student.tdmu.edu.vn

__7. Tính cấp thiết của đề tài:__

An ninh, an toàn nơi công cộng là nhu cầu thiết yếu của xã hội hiện đại. Camera giám sát (CCTV) đã được lắp đặt phổ biến tại trường học, bệnh viện, nhà ga, trung tâm thương mại, khu dân cư và nhà máy; tuy nhiên phần lớn hệ thống vẫn chỉ ghi hình và phụ thuộc vào con người quan sát. Nghiên cứu kinh điển của Green (1999) về giám sát video cho thấy sau khoảng 20 phút theo dõi liên tục, khả năng phát hiện sự kiện của người trực giảm rõ rệt \[1\]; một nhân viên bảo vệ phải theo dõi hàng chục màn hình cùng lúc nên rất dễ bỏ sót sự cố. Khi xảy ra sự việc, camera thường chỉ được dùng để xem lại, nghĩa là sự việc đã xảy ra và không còn kịp thời can thiệp.

Các hành vi bất thường của con người như té ngã, ngất xỉu hoặc nằm bất động kéo dài (đặc biệt với người già, người bệnh), xô xát, đánh nhau, tụ tập đông bất thường, đi vào khu vực cấm hoặc lảng vảng đáng ngờ đều cần được phát hiện sớm. Ví dụ, té ngã là nguyên nhân hàng đầu gây thương tích ở người cao tuổi, và thời gian chờ được hỗ trợ sau ngã càng dài thì hậu quả càng nghiêm trọng \[2\]. Tại Việt Nam, Nghị quyết số 57\-NQ/TW nhấn mạnh yêu cầu đột phá khoa học, công nghệ, chuyển đổi số và ứng dụng trí tuệ nhân tạo vào đời sống \[10\], đồng thời Luật Bảo vệ dữ liệu cá nhân năm 2025 đặt ra yêu cầu chặt chẽ về xử lý hình ảnh, dữ liệu cá nhân \[11\].

Các giải pháp giám sát thông minh hiện có còn nhiều hạn chế: (i) phương pháp phân tích chuyển động cổ điển (trừ nền, ngưỡng) nhạy với ánh sáng và dễ báo động giả; (ii) mô hình học sâu thuần túy trên video RGB (3D\-CNN, Two\-Stream) tốn tài nguyên tính toán, phụ thuộc nền cảnh và khó chạy thời gian thực trên phần cứng phổ thông \[3\]; (iii) các hệ thống chỉ phát hiện “có người” hoặc “có vật thể” mà không hiểu chuyển động và cấu trúc cơ thể; (iv) kết quả đầu ra thường là nhãn nhị phân “bình thường/bất thường” không có mức độ nguy cơ nên người vận hành khó ưu tiên xử lý; (v) việc lưu và truyền video thô gây rủi ro về quyền riêng tư.

Một hướng tiếp cận hiệu quả là biểu diễn con người bằng khung xương (skeleton) 17 điểm khớp: khung xương gọn nhẹ, không phụ thuộc màu sắc, nền cảnh và giúp giảm thông tin nhận dạng cá nhân. Chuỗi khung xương theo thời gian được phân tích bằng mạng đồ thị tích chập không gian – thời gian (Skeleton GCN: ST\-GCN \[5\], CTR\-GCN) – mô hình đã được kiểm chứng rộng rãi, có mã nguồn mở và huấn luyện ổn định, học đồng thời cấu trúc cơ thể và chuyển động theo thời gian. Trọng tâm của đề tài là kết hợp Skeleton GCN với Mamba \[6\] – kiến trúc mô hình không gian trạng thái chọn lọc rất mới, có độ phức tạp tuyến tính theo độ dài chuỗi: GCN học cấu trúc cơ thể tại mỗi khung hình, còn Mamba học động học chuyển động dài hạn qua chuỗi khung hình; ST\-GCN, CTR\-GCN được dùng làm mô hình cơ sở để so sánh. Bên cạnh đó, thay vì dùng thêm một bộ phân loại học máy (XGBoost \[7\], Random Forest \[8\], SVM \[9\]) để học lại kết quả mà mô hình học sâu đã đưa ra, đề tài sử dụng các đặc trưng thủ công có ý nghĩa vật lý (góc nghiêng thân, vận tốc rơi, thời gian bất động…) như một hệ luật để kiểm chứng chéo và giải thích kết quả, giúp hệ thống minh bạch, nhẹ và dễ giải thích.

Vì vậy, đề tài tập trung nghiên cứu thuật toán phát hiện hành vi bất thường gồm ba tầng: Tầng 1 \- Computer Vision (Camera \+ OpenCV \+ YOLO26 \+ Pose Estimation) phát hiện người, theo vết và trích xuất khung xương; Tầng 2 \- Deep Learning (Skeleton GCN \+ Mamba – thuật toán trọng tâm của đề tài) phân tích cấu trúc cơ thể và chuyển động theo thời gian; Tầng 3 \- Đánh giá rủi ro và Giải thích mô hình (Explainable AI \- XAI) dùng hệ luật dựa trên đặc trưng thủ công để kiểm chứng chéo kết quả Tầng 2 và giải thích lý do cảnh báo. Việc xây dựng hệ thống cảnh báo hoàn chỉnh (giao diện giám sát, gửi thông báo) không thuộc phạm vi đề tài và được đưa vào hướng phát triển.

__8. Mục tiêu của đề tài:__

__*Mục tiêu tổng quát:*__

Nghiên cứu, đề xuất và đánh giá thuật toán phát hiện hành vi bất thường của con người dựa trên chuỗi khung xương, trong đó trọng tâm là mô hình kết hợp Skeleton GCN và Mamba, có khả năng giải thích kết quả, làm nền tảng cho các hệ thống giám sát thông minh góp phần nâng cao an toàn tại các không gian công cộng như trường học, hành lang, thư viện, ký túc xá.

__*Mục tiêu cụ thể:*__

\- Khảo sát các loại hành vi bất thường cần phát hiện; xây dựng bộ dữ liệu chuỗi khung xương gồm các lớp: bình thường, té ngã, nằm/bất động kéo dài, xô xát/đánh nhau. Dữ liệu gồm hai nguồn: phần lớn khai thác từ các bộ dữ liệu công khai đã có nhãn (NTU RGB\+D, UR Fall Detection, Le2i), phần còn lại là video tự quay thực tế tại hành lang, phòng học của Trường với sự đồng ý của người tham gia; nhờ phần lớn dữ liệu đã có nhãn sẵn, khối lượng gán nhãn mới trong tháng 10\-11/2026 là khả thi.

\- Xây dựng Tầng 1: phát hiện người bằng YOLO26 (phiên bản chính thức mới nhất của Ultralytics \[18\]), theo vết ByteTrack, ước lượng tư thế 17 điểm khớp (YOLO26\-pose) và chuẩn hóa chuỗi khung xương; đảm bảo phát hiện người chính xác và duy trì ID ổn định khi bị che khuất.

\- Mục tiêu trọng tâm – Xây dựng Tầng 2: đề xuất mô hình kết hợp Skeleton GCN và Mamba (GCN học quan hệ không gian giữa các khớp, khối Mamba học phụ thuộc thời gian dài hạn) để nhận dạng hành vi trên chuỗi khung xương; so sánh với các mô hình cơ sở ST\-GCN, CTR\-GCN và biến thể dùng Transformer trên dữ liệu công khai và dữ liệu tự quay; hướng tới độ chính xác cao với chi phí tính toán thấp.

\- Xây dựng Tầng 3 – Đánh giá rủi ro và Giải thích mô hình (XAI): hệ luật (rule\-based system) dựa trên đặc trưng thủ công (góc thân, vận tốc rơi, tỉ lệ hộp bao, thời gian bất động, thời gian sau sự kiện…) để kiểm chứng chéo (cross\-validate) kết quả Tầng 2 và giải thích lý do cảnh báo (ví dụ: cảnh báo vì góc thân người giảm đột ngột và vận tốc hông tăng cao); ưu tiên hạn chế bỏ sót các trường hợp rủi ro cao.

\- Đánh giá thuật toán trên tập kiểm tra của dữ liệu công khai và video tự quay tại trường (độ chính xác, F1, số tham số, tốc độ suy luận); thí nghiệm loại bỏ thành phần (ablation) để chứng minh hiệu quả của khối Mamba và hệ luật XAI.

__9. Tổng quan tình hình nghiên cứu liên quan đến đề tài:__

Phát hiện hành vi bất thường trong video (Video Anomaly Detection \- VAD) là bài toán được nghiên cứu rộng rãi. Nayak và cộng sự \[3\] tổng hợp các phương pháp học sâu cho VAD và chỉ ra ba hướng chính: giám sát yếu với video đa thể hiện (Sultani và cộng sự \[4\] đề xuất bộ dữ liệu UCF\-Crime và phương pháp học xếp hạng theo đoạn video), tái tạo/dự đoán khung hình bất thường và phân loại hành động. Các phương pháp thuần RGB cho kết quả tốt trên dữ liệu chuẩn nhưng nhạy với nền cảnh, ánh sáng, khó giải thích và tốn tài nguyên tính toán.

Theo hướng sử dụng khung xương, Yan và cộng sự \[5\] đề xuất ST\-GCN, xem khung xương người là đồ thị không gian – thời gian và đạt kết quả vượt trội trên Kinetics\-Skeleton và NTU RGB\+D \[12\]. Các biến thể như 2s\-AGCN, CTR\-GCN tiếp tục cải thiện độ chính xác nhờ đồ thị thích nghi. Gần đây, Mamba \[6\] \- mô hình không gian trạng thái (State Space Model) chọn lọc \- cho thấy khả năng mô hình hóa chuỗi dài với độ phức tạp tuyến tính và đang được giới nghiên cứu đánh giá là giải pháp thay thế cho Transformer ở các tác vụ cần tốc độ. Một số nghiên cứu gần đây đã bắt đầu áp dụng Mamba cho dữ liệu khung xương, nhưng hướng này còn rất mới và hầu như chưa được khai thác cho bài toán phát hiện hành vi bất thường trong giám sát; đây là khoảng trống mà đề tài hướng tới, với ST\-GCN/CTR\-GCN được dùng làm mô hình cơ sở để so sánh.

Ở tầng thị giác, họ YOLO \[13\] là lựa chọn phổ biến cho phát hiện đối tượng thời gian thực; YOLO11 \[14\] và phiên bản mới nhất YOLO26 \[18\] cùng các biến thể ước lượng tư thế (YOLO\-Pose \[15\]) cho phép phát hiện người và 17 điểm khớp trong một lần suy luận, thuận lợi hơn các cách tiếp cận hai giai đoạn như OpenPose \[16\]. YOLO26 được thiết kế hướng tới tốc độ: suy luận đầu\-cuối không cần bước hậu xử lý NMS, lược bỏ khối DFL nên nhanh hơn đáng kể trên CPU, đồng thời giảm hiện tượng bỏ sót người khi nhiều người đứng chồng lấn. ByteTrack \[17\] giúp theo vết nhiều người ổn định kể cả khi độ tin cậy phát hiện thấp. Trong phát hiện té ngã, Mubashir và cộng sự \[2\] tổng quan các nguyên lý dựa trên camera, cảm biến đeo và cảm biến môi trường; hướng dựa trên camera và tư thế được đánh giá là không xâm lấn và ít gây bất tiện. Lưu ý: YOLO26 không phải lỗi đánh máy mà là tên phiên bản chính thức do Ultralytics phát hành năm 2026 \[18\], kế tiếp YOLO11 \[14\]; đề tài dùng YOLO26\-pose làm mô hình chính và YOLO11\-pose làm mô hình đối chứng.

Về học máy, XGBoost \[7\], Random Forest \[8\] và SVM \[9\] là các bộ phân loại mạnh, nhanh và thường được dùng ở tầng quyết định cuối trên đặc trưng đã trích xuất. Tuy nhiên, dùng thêm một mô hình học máy chỉ để phân loại lại kết quả mà mô hình học sâu đã đưa ra là dư thừa và làm chậm hệ thống. Vì vậy, đề tài chỉ dùng các thuật toán này làm mô hình đối chứng (baseline) khi đánh giá, còn Tầng 3 được thiết kế theo hướng AI giải thích được (Explainable AI \- XAI): hệ luật dựa trên đặc trưng thủ công kiểm chứng chéo kết quả học sâu và nêu rõ lý do cảnh báo. Bảng 1 tóm tắt so sánh các hướng tiếp cận.

__Bảng 1. So sánh các hướng tiếp cận phát hiện hành vi bất thường__

| Tiêu chí | Giám sát thủ công / trừ nền | Học sâu RGB thuần (3D-CNN…) | Skeleton GCN + Mamba + XAI (đề xuất) |
| --- | --- | --- | --- |
| Độ chính xác nhận dạng hành vi | Thấp | Cao | Cao (khung xương + chuỗi thời gian) |
| Độc lập với nền cảnh, ánh sáng | Kém | Trung bình | Tốt (dựa trên khung xương) |
| Chi phí tính toán | Thấp | Cao | Trung bình (khung xương gọn, Mamba có độ phức tạp tuyến tính) |
| Khả năng giải thích | Cao nhưng thô | Thấp | Cao (hệ luật XAI nêu rõ lý do cảnh báo) |
| Rủi ro quyền riêng tư | Cao (xem video) | Cao (lưu video) | Thấp (chỉ xử lý khung xương) |

__*Khoảng trống nghiên cứu:*__

Từ tổng quan có thể thấy: (i) mô hình Mamba trên chuỗi khung xương còn rất mới, hầu như chưa được nghiên cứu cho phát hiện hành vi bất thường trong giám sát; ít công trình kết hợp đồng thời cả ba thành phần CV \- DL \- XAI trong cùng một thuật toán; (ii) phần lớn nghiên cứu dừng ở nhãn nhị phân bình thường/bất thường, thiếu đánh giá mức độ rủi ro; (iii) thiếu so sánh có hệ thống giữa các kiến trúc mô hình hóa thời gian (tích chập thời gian, Transformer, Mamba) trên cùng dữ liệu khung xương; (iv) thiếu dữ liệu và thử nghiệm trong bối cảnh Việt Nam (hành lang, lớp học, ký túc xá đông người, che khuất nhiều); (v) kết quả của mô hình học sâu thường khó giải thích. Đề tài hướng tới lấp các khoảng trống này ở quy mô phù hợp nguồn lực sinh viên.

__*Tính mới và điểm sáng tạo của đề tài:*__

\- Đóng góp khoa học chính: đề xuất mô hình kết hợp Skeleton GCN và Mamba – thuật toán mới – để nhận dạng hành vi bất thường trên chuỗi khung xương, đánh giá so sánh với ST\-GCN, CTR\-GCN và Transformer; kết hợp với hệ luật đặc trưng vật lý giải thích được, tạo thành thuật toán nhẹ, chính xác và minh bạch.

\- Quy trình thuật toán ba tầng: Trích xuất khung xương → Skeleton GCN \+ Mamba → Giải thích mô hình (XAI), mỗi tầng đảm nhận một vai trò rõ ràng, có thể thay thế độc lập.

\- Tầng XAI dùng đặc trưng thủ công có ý nghĩa vật lý (góc thân, vận tốc rơi, thời gian bất động) như một hệ luật kiểm chứng chéo kết quả Tầng 2, cho phép giải thích lý do cảnh báo mà không làm chậm hệ thống.

\- Riêng tư theo thiết kế (privacy\-by\-design): thuật toán chỉ làm việc trên chuỗi khung xương, không cần lưu video thô; phù hợp Luật Bảo vệ dữ liệu cá nhân \[11\].

\- So sánh có hệ thống với các mô hình cơ sở và thí nghiệm ablation chứng minh đóng góp của khối Mamba và hệ luật XAI.

__10. Đối tượng, phạm vi nghiên cứu, cách tiếp cận và phương pháp nghiên cứu:__

__*Đối tượng nghiên cứu:*__

\- Hành vi của con người trong video giám sát: té ngã, nằm/bất động kéo dài, xô xát/đánh nhau và hành vi bình thường (đi, đứng, ngồi, chạy chậm).

\- Các phương pháp thị giác máy tính (phát hiện, theo vết, ước lượng tư thế), học sâu (Skeleton GCN kết hợp Mamba; ST\-GCN, CTR\-GCN làm cơ sở), AI giải thích được (hệ luật kiểm chứng chéo; XGBoost, Random Forest, SVM làm đối chứng), học chuyển giao và tăng cường dữ liệu khung xương.

__*Phạm vi nghiên cứu:*__

\- Dữ liệu: dữ liệu công khai (NTU RGB\+D, UR Fall Detection, Le2i) và video tự quay tại 02\-03 khu vực trong khuôn viên Trường Đại học Thủ Dầu Một (hành lang, phòng học/thư viện) được đơn vị quản lý đồng ý.

\- Hành vi: tập trung 03 nhóm bất thường (té ngã, nằm/bất động kéo dài, xô xát/đánh nhau); các hành vi khác (lảng vảng, xâm nhập vùng cấm, tụ tập đông, hút thuốc…) thuộc hướng phát triển.

\- Thiết bị: camera để quay dữ liệu và 01 máy tính có GPU để huấn luyện, đánh giá thuật toán.

\- Nội dung: tập trung nghiên cứu, huấn luyện và đánh giá thuật toán (ngoại tuyến trên dữ liệu và video quay sẵn); không xây dựng hệ thống cảnh báo hoàn chỉnh, không nhận dạng danh tính.

__*Cách tiếp cận:*__

Đề tài tiếp cận liên ngành (thị giác máy tính, học sâu, học máy) theo chu trình nghiên cứu khoa học thiết kế (Design Science Research): xác định vấn đề → thiết kế → xây dựng mô hình → thử nghiệm, đánh giá → hiệu chỉnh. Đề tài tập trung vào thuật toán, trọng tâm là Tầng 2 – Skeleton GCN \+ Mamba. Thuật toán gồm ba tầng (Hình 1), mỗi tầng được đánh giá riêng và đánh giá tổng thể trên tập kiểm tra.

| TẦNG 1 – COMPUTER VISION<br>Camera + OpenCV + YOLO + Pose Estimation<br>Phát hiện người, trích xuất tư thế và khung xương |
| --- |
| ↓ |
| TẦNG 2 – DEEP LEARNING<br>Skeleton GCN + Mamba (thuật toán trọng tâm)<br>Phân tích cấu trúc cơ thể và chuyển động theo thời gian |
| ↓ |
| TẦNG 3 – ĐÁNH GIÁ RỦI RO VÀ GIẢI THÍCH MÔ HÌNH (XAI)<br>Hệ luật dựa trên đặc trưng thủ công (Rule-based)<br>Kiểm chứng chéo kết quả Tầng 2 và giải thích lý do cảnh báo |

*Hình 1. Quy trình thuật toán ba tầng đề xuất*

__*Nguyên lý hoạt động của từng tầng:*__

\- __Tầng 1 – Computer Vision: __Video (dữ liệu công khai hoặc tự quay) → OpenCV đọc khung hình, tiền xử lý (đổi kích thước, cân bằng sáng) → YOLO26 phát hiện người → ByteTrack gán ID → YOLO26\-pose trích 17 điểm khớp mỗi người. Đầu ra: chuỗi khung xương X ∈ R^(T×17×C) (C = tọa độ x, y và độ tin cậy) cho mỗi ID, cửa sổ trượt gồm T khung hình liên tiếp (độ dài xác định qua thực nghiệm), có chuẩn hóa theo hộp bao, nội suy điểm khớp bị khuyết và làm mượt quỹ đạo khung xương bằng bộ lọc Kalman.

\- __Tầng 2 – Deep Learning:__ Chuỗi khung xương đi qua các khối Skeleton GCN học quan hệ không gian giữa các khớp tại mỗi khung hình; chuỗi đặc trưng thu được tiếp tục đi qua các khối Mamba (mô hình không gian trạng thái chọn lọc) để học phụ thuộc thời gian dài hạn với độ phức tạp tuyến tính. ST\-GCN, CTR\-GCN (dùng tích chập thời gian) và biến thể thay Mamba bằng Transformer được dùng làm mô hình đối chứng. Đầu ra gồm xác suất các lớp hành vi và vector đặc trưng (embedding).

\- __Tầng 3 – Đánh giá rủi ro và Giải thích mô hình (XAI):__ Các đặc trưng thủ công (Bảng 2) như góc nghiêng thân, vận tốc rơi, thời gian bất động được dùng như một hệ luật (rule\-based system) để kiểm chứng chéo kết quả Tầng 2 và xác định mức rủi ro (Bình thường – Nghi ngờ – Bất thường). Khi luật và mô hình học sâu thống nhất, hệ thống đưa ra lời giải thích cho cảnh báo (ví dụ: cảnh báo té ngã vì góc thân người giảm đột ngột và vận tốc hông tăng cao); khi không thống nhất, sự kiện được hạ mức để giảm cảnh báo giả. Ngưỡng của các luật được hiệu chỉnh trên tập kiểm định.

Kết quả cuối cùng của thuật toán được tổng hợp theo công thức R(t) = α·P\_DL(t) \+ β·P\_XAI(t), trong đó P\_DL là xác suất bất thường từ mô hình Skeleton GCN \+ Mamba, P\_XAI là điểm kiểm chứng từ hệ luật Tầng 3 và α \+ β = 1 (tham số được hiệu chỉnh trên tập kiểm định). Một hành vi được kết luận là bất thường khi R(t) vượt ngưỡng trong một số khung hình liên tiếp (ngưỡng xác định qua thực nghiệm).

__Bảng 2. Các đặc trưng thủ công và hành vi bất thường tương ứng__

| Hành vi bất thường | Đặc trưng nhận biết | Kỹ thuật |
| --- | --- | --- |
| Té ngã | Tâm khối hạ nhanh; góc thân so với phương thẳng đứng tăng; tỉ lệ rộng/cao hộp bao > 1; sau đó bất động | Vận tốc/gia tốc khớp hông, góc thân, tỉ lệ hộp bao; Skeleton GCN; luật XAI kiểm chứng chéo |
| Nằm / bất động kéo dài | Tư thế nằm; tốc độ khớp ≈ 0 trong thời gian dài | Thời gian bất động, góc thân; luật XAI theo thời gian |
| Xô xát / đánh nhau | Hai người ở gần, vận tốc tay-chân lớn, chuyển động hỗn loạn, tay duỗi hướng về đối tượng khác | Khoảng cách giữa các ID, năng lượng chuyển động tay-chân; GCN đa người; luật XAI kiểm chứng chéo |

__*Phương pháp nghiên cứu:*__

\- Nghiên cứu tài liệu: giám sát video thông minh, phát hiện bất thường, ước lượng tư thế, mạng GCN, mô hình không gian trạng thái Mamba, AI giải thích được (XAI) và học chuyển giao.

\- Khảo sát: tìm hiểu các loại sự cố thường gặp trong trường học để xác định các lớp hành vi bất thường cần nhận dạng.

\- Thực nghiệm: thu thập và gán nhãn dữ liệu; huấn luyện, tinh chỉnh từng tầng; so sánh YOLO26\-pose với YOLO11\-pose (độ chính xác điểm khớp, FPS, độ trễ trên cùng thiết bị); so sánh mô hình đề xuất Skeleton GCN \+ Mamba với ST\-GCN, CTR\-GCN và biến thể dùng Transformer (độ chính xác, số tham số, tốc độ suy luận); so sánh hệ luật XAI với các bộ phân loại đối chứng XGBoost/Random Forest/SVM; thí nghiệm loại bỏ thành phần (ablation): có/không có khối Mamba, có/không có hệ luật XAI.

\- Đánh giá định lượng: mAP@0.5, Precision, Recall, F1, ma trận nhầm lẫn, ROC\-AUC cho mô hình thành phần; số tham số, FLOPs, tốc độ suy luận và bộ nhớ của mô hình.

\- Học chuyển giao (Transfer Learning) và thích nghi miền (Domain Adaptation): do video công khai thường quay trong phòng lab với góc máy lý tưởng, khác với video tự quay ở hành lang, lớp học (góc quay, ánh sáng, mức độ che khuất), đề tài sử dụng dữ liệu công khai (NTU RGB\+D, UR Fall) để huấn luyện trước (pre\-train) giúp mô hình học cấu trúc khung xương cơ bản, sau đó dùng tập dữ liệu tự quay tại trường để tinh chỉnh (fine\-tune) cho phù hợp với ngữ cảnh thực tế.

\- Chia dữ liệu theo người/theo kịch bản (không để cùng một người xuất hiện ở cả tập huấn luyện và kiểm tra) nhằm tránh đánh giá quá lạc quan.

__*Thách thức kỹ thuật và hướng xử lý:*__

\- Người bị che khuất, đông người: dùng ByteTrack, nội suy điểm khớp khuyết, áp dụng bộ lọc Kalman để làm mượt quỹ đạo khung xương, giảm trọng số điểm khớp có độ tin cậy thấp và nới cửa sổ thời gian, giúp mô hình hoạt động ổn định trong lớp học hoặc hành lang đông người.

\- Mất cân bằng dữ liệu (hành vi bất thường hiếm): tăng cường dữ liệu khung xương (xoay, co giãn, nhiễu), trọng số lớp, lấy mẫu lại các lớp hiếm, kết hợp dữ liệu công khai.

\- Ánh sáng yếu, góc camera thay đổi: dùng khung xương thay cho ảnh thô, chuẩn hóa theo hộp bao, tăng cường dữ liệu theo góc nhìn.

\- Báo động giả (ngồi xổm, cúi nhặt đồ, thể thao, đùa giỡn): bổ sung lớp “gần giống bất thường” khi huấn luyện, dùng đặc trưng thời gian bất động sau sự kiện và ngữ cảnh khu vực.

\- Mamba còn mới, mã nguồn cho dữ liệu khung xương hạn chế: kế thừa mã nguồn mở của Mamba và ST\-GCN/CTR\-GCN, xây dựng mô hình theo từng bước (thay dần tích chập thời gian bằng khối Mamba), so sánh trên cùng cấu hình huấn luyện để kết quả công bằng.

\- Quyền riêng tư: chỉ lưu chuỗi khung xương sau khi trích xuất, không công bố video gốc, người tham gia quay dữ liệu ký phiếu đồng ý.

__11. Nội dung nghiên cứu và tiến độ thực hiện:__

__11.1. Nội dung nghiên cứu:__

Nội dung nghiên cứu được tổ chức thành năm chương:

__Chương 1. Mở đầu__

      1\.1. Tính cấp thiết của đề tài

      1\.2. Tổng quan nghiên cứu liên quan và khoảng trống nghiên cứu

      1\.3. Mục tiêu, nhiệm vụ nghiên cứu

      1\.4. Đối tượng và phạm vi nghiên cứu

      1\.5. Cách tiếp cận và phương pháp nghiên cứu

      1\.6. Cấu trúc báo cáo

__Chương 2. Cơ sở lý thuyết và công nghệ liên quan__

      2\.1. Bài toán giám sát thông minh và phát hiện hành vi bất thường của con người

      2\.2. Thị giác máy tính: OpenCV, phát hiện đối tượng họ YOLO (YOLO11, YOLO26), theo vết ByteTrack

      2\.3. Ước lượng tư thế người và biểu diễn khung xương

      2\.4. Học sâu trên chuỗi khung xương: mạng đồ thị tích chập (ST\-GCN, CTR\-GCN) và mô hình không gian trạng thái Mamba

      2\.5. AI giải thích được (XAI), hệ luật kiểm chứng chéo và các độ đo đánh giá

      2\.6. Học chuyển giao, tăng cường dữ liệu khung xương và các độ đo đánh giá

__Chương 3. Phân tích bài toán và thiết kế giải pháp__

      3\.1. Phân tích bài toán và xác định các lớp hành vi bất thường

      3\.2. Xây dựng bộ dữ liệu khung xương và quy trình gán nhãn

      3\.3. Thiết kế Tầng 1: phát hiện người, theo vết và trích xuất khung xương

      3\.4. Thiết kế Tầng 2: đề xuất mô hình Skeleton GCN \+ Mamba

      3\.5. Thiết kế Tầng 3: Đánh giá rủi ro và Giải thích mô hình (XAI) dựa trên hệ luật đặc trưng thủ công

      3\.6. Thiết kế quy trình huấn luyện, đánh giá và bảo vệ dữ liệu

__Chương 4. Thực nghiệm và đánh giá thuật toán__

      4\.1. Môi trường, thiết bị và kịch bản thực nghiệm

      4\.2. Huấn luyện và đánh giá các mô hình thành phần

      4\.3. So sánh mô hình Skeleton GCN \+ Mamba với ST\-GCN, CTR\-GCN, Transformer và thí nghiệm ablation

      4\.4. Chạy thử thuật toán trên video tự quay tại trường

      4\.5. Đánh giá độ chính xác, tốc độ suy luận và khả năng giải thích

      4\.6. Phân tích kết quả, hạn chế và thảo luận

__Chương 5. Kết luận và hướng phát triển__

      5\.1. Kết quả đạt được so với mục tiêu nghiên cứu

      5\.2. Giới hạn của nghiên cứu

      5\.3. Hướng phát triển (mở rộng hành vi, xây dựng hệ thống cảnh báo hoàn chỉnh, triển khai trên thiết bị biên, phát triển kết quả thành bài báo khoa học)

__11.2. Tiến độ thực hiện__

| Thời gian | Các nội dung, công việc thực hiện | Sản phẩm | Người thực hiện |
| --- | --- | --- | --- |
| 09/2026 | Khảo sát tài liệu và thực trạng giám sát (loại sự cố, vị trí camera, khung giờ rủi ro); xin phép quay dữ liệu; đặc tả yêu cầu; lập đề cương. | Bảng tổng quan tài liệu, báo cáo khảo sát, đặc tả yêu cầu, kế hoạch thử nghiệm. | Chủ trì: Đinh Thị Thu Trang<br>Phối hợp: cả nhóm |
| 10-11/2026 | Chuẩn bị môi trường huấn luyện (máy tính có GPU); khai thác dữ liệu công khai và quay, gán nhãn video tại trường, làm sạch dữ liệu; xây dựng Tầng 1 (YOLO26, ByteTrack, YOLO26-pose, bộ lọc Kalman; đối chứng với YOLO11); huấn luyện trước (pre-train) các mô hình cơ sở ST-GCN, CTR-GCN và bản đầu mô hình Skeleton GCN + Mamba trên dữ liệu công khai. | Bộ dữ liệu khung xương có nhãn; mô hình phiên bản 1 và kết quả đánh giá thành phần. | Chủ trì: Lữ Thành Đạt<br>Phối hợp: Nguyễn Phạm Đại Phúc, Trịnh Phan Anh Khoa |
| 12/2026 | Trọng tâm thuật toán: hoàn thiện, tinh chỉnh (fine-tune) mô hình Skeleton GCN + Mamba trên dữ liệu tự quay; xây dựng đặc trưng thủ công và Tầng 3 (hệ luật XAI kiểm chứng chéo; đối chứng XGBoost/Random Forest/SVM); so sánh với ST-GCN, CTR-GCN, Transformer; thí nghiệm ablation. | Mô hình Skeleton GCN + Mamba; pipeline CV → DL → XAI; báo cáo so sánh thuật toán. | Chủ trì: Đinh Thị Thu Trang<br>Phối hợp: Lữ Thành Đạt |
| 01/2027 | Tối ưu mô hình Skeleton GCN + Mamba (siêu tham số, kích thước mô hình); thí nghiệm ablation; phân tích các trường hợp nhận dạng sai. | Mô hình tối ưu; kết quả ablation và phân tích lỗi. | Chủ trì: Trịnh Phan Anh Khoa<br>Phối hợp: Nguyễn Phạm Đại Phúc |
| 02/2027 | Đánh giá thuật toán trên video tự quay tại trường; so sánh tổng thể với các mô hình cơ sở; hoàn thiện hệ luật XAI và hiệu chỉnh ngưỡng. | Báo cáo kết quả thực nghiệm và số liệu đánh giá. | Chủ trì: Nguyễn Phạm Đại Phúc<br>Phối hợp: cả nhóm |
| 03/2027 | Viết báo cáo tổng kết; chuẩn bị slide, video minh họa kết quả thuật toán và trình bày nghiệm thu. | Báo cáo tổng kết, slide, video minh họa. | Chủ trì: Đinh Thị Thu Trang<br>Phối hợp: cả nhóm |

__12. Sản phẩm và khả năng ứng dụng:__

__12.1. Sản phẩm:__

\- Thuật toán nhận dạng hành vi bất thường dựa trên mô hình kết hợp Skeleton GCN và Mamba (sản phẩm chính), kèm kết quả đánh giá so sánh với các mô hình cơ sở.

\- Bộ dữ liệu chuỗi khung xương có nhãn (kết hợp dữ liệu công khai và dữ liệu tự quay tại trường) cùng quy trình thu thập, gán nhãn và ẩn danh hóa.

\- Các mô hình đã huấn luyện (mô hình đề xuất Skeleton GCN \+ Mamba; YOLO26\-pose; các mô hình cơ sở ST\-GCN/CTR\-GCN), hệ luật XAI của Tầng 3, mã nguồn và tài liệu hướng dẫn cài đặt, vận hành.

\- Báo cáo tổng kết đề tài, slide trình bày và video minh họa kết quả nhận dạng của thuật toán.

__12.2. Khả năng ứng dụng:__

\- Khi tích hợp vào hệ thống giám sát, có thể triển khai tại hành lang, giảng đường, thư viện, ký túc xá, bãi xe của Trường Đại học Thủ Dầu Một và các cơ sở giáo dục khác để phát hiện sớm té ngã, bất động kéo dài, xô xát.

\- Ứng dụng chăm sóc người cao tuổi, bệnh viện, nhà dưỡng lão (phát hiện té ngã, nằm bất động); khu dân cư, nhà máy, trung tâm thương mại (xâm nhập, tụ tập).

\- Thuật toán có thể tích hợp vào các hệ thống camera giám sát sẵn có; chỉ cần bổ sung máy tính xử lý dùng chung cho nhiều camera.

\- Mở rộng: phát triển kết quả nghiên cứu mô hình Skeleton GCN \+ Mamba thành bài báo khoa học hướng tới công bố quốc tế, xây dựng hệ thống cảnh báo hoàn chỉnh (giao diện giám sát, gửi thông báo qua bot Zalo), triển khai trên thiết bị biên, nhận dạng thêm hành vi (lảng vảng, xâm nhập vùng cấm, tụ tập, hút thuốc, mang vũ khí, bỏ quên đồ vật), kết hợp âm thanh, tích hợp với hệ thống an ninh tòa nhà.

\- Áp dụng ở quy mô lớn cần đánh giá thêm độ ổn định dài hạn, khác biệt góc đặt camera, đạo đức dữ liệu và tuân thủ quy định bảo vệ dữ liệu cá nhân.

__13. Tài liệu tham khảo:__

\[1\] M. Green, “The appropriate and effective use of security technologies in U.S. schools,” U.S. Department of Justice, National Institute of Justice, 1999.

\[2\] M. Mubashir, L. Shao, and L. Seed, “A survey on fall detection: Principles and approaches,” Neurocomputing, vol. 100, pp. 144\-152, 2013.

\[3\] R. Nayak, U. C. Pati, and S. K. Das, “A comprehensive review on deep learning\-based methods for video anomaly detection,” Image and Vision Computing, vol. 106, Art. no. 104078, 2021.

\[4\] W. Sultani, C. Chen, and M. Shah, “Real\-world anomaly detection in surveillance videos,” in Proc. IEEE Conf. Computer Vision and Pattern Recognition (CVPR), 2018, pp. 6479\-6488.

\[5\] S. Yan, Y. Xiong, and D. Lin, “Spatial temporal graph convolutional networks for skeleton\-based action recognition,” in Proc. AAAI Conf. Artificial Intelligence, 2018, pp. 7444\-7452.

\[6\] A. Gu and T. Dao, “Mamba: Linear\-time sequence modeling with selective state spaces,” arXiv preprint arXiv:2312.00752, 2023.

\[7\] T. Chen and C. Guestrin, “XGBoost: A scalable tree boosting system,” in Proc. ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining, 2016, pp. 785\-794.

\[8\] L. Breiman, “Random forests,” Machine Learning, vol. 45, no. 1, pp. 5\-32, 2001.

\[9\] C. Cortes and V. Vapnik, “Support\-vector networks,” Machine Learning, vol. 20, no. 3, pp. 273\-297, 1995.

\[10\] Bộ Chính trị, “Nghị quyết số 57\-NQ/TW ngày 22/12/2024 về đột phá phát triển khoa học, công nghệ, đổi mới sáng tạo và chuyển đổi số quốc gia,” Hà Nội, 2024.

\[11\] Quốc hội nước CHXHCN Việt Nam, “Luật Bảo vệ dữ liệu cá nhân,” Luật số 91/2025/QH15, 2025.

\[12\] A. Shahroudy, J. Liu, T.\-T. Ng, and G. Wang, “NTU RGB\+D: A large scale dataset for 3D human activity analysis,” in Proc. IEEE Conf. Computer Vision and Pattern Recognition (CVPR), 2016, pp. 1010\-1019.

\[13\] J. Redmon, S. Divvala, R. Girshick, and A. Farhadi, “You only look once: Unified, real\-time object detection,” in Proc. IEEE Conf. Computer Vision and Pattern Recognition (CVPR), 2016, pp. 779\-788.

\[14\] R. Khanam and M. Hussain, “YOLOv11: An overview of the key architectural enhancements,” arXiv preprint arXiv:2410.17725, 2024.

\[15\] D. Maji, S. Nagori, M. Mathew, and D. Poddar, “YOLO\-Pose: Enhancing YOLO for multi person pose estimation using object keypoint similarity loss,” in Proc. IEEE/CVF CVPR Workshops, 2022, pp. 2637\-2646.

\[16\] Z. Cao, G. Hidalgo, T. Simon, S.\-E. Wei, and Y. Sheikh, “OpenPose: Realtime multi\-person 2D pose estimation using part affinity fields,” IEEE Trans. Pattern Analysis and Machine Intelligence, vol. 43, no. 1, pp. 172\-186, 2021.

\[17\] Y. Zhang, P. Sun, Y. Jiang, D. Yu, F. Weng, Z. Yuan, et al., “ByteTrack: Multi\-object tracking by associating every detection box,” in Proc. European Conf. Computer Vision (ECCV), 2022, pp. 1\-21.

\[18\] Ultralytics, “Ultralytics YOLO26,” Ultralytics Docs, 2026. \[Online\]. Available: https://docs.ultralytics.com/models/yolo26/

__14. Kinh phí thực hiện đề tài:__

Tổng kinh phí thực hiện: __4.990.000 đồng__

*(Bằng chữ: Bốn triệu chín trăm chín mươi nghìn đồng chẵn.)*

*Thành phố Hồ Chí Minh, ngày 11 tháng 11 năm 2026*

__GIẢNG VIÊN__

__HƯỚNG DẪN__

*(Ký, ghi rõ họ tên)*

    

__Ts. Huỳnh Nguyễn Thành Luân__

__SINH VIÊN__

__CHỊU TRÁCH NHIỆM CHÍNH__

*(Ký, ghi rõ họ tên)*

![](De\_cuong\_NCKH\_sua\_theo\_gop\_y\_thay\_files/image\_002.png)

__Đinh Thị Thu Trang__

__LÃNH ĐẠO VIỆN__

*(Ký, ghi rõ họ tên)*

