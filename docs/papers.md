# Ghi chú đọc lướt các bài báo gốc (s06)

Ghi chú do Claude soạn mẫu từ nội dung PDF; Đức cần đọc abstract và đối chiếu lại bằng lời của mình.

## Bài 1: Generating and Personalizing Bundle Recommendations on Steam (Pathak, Gupta, McAuley, SIGIR 2017)
- Bài toán: (a) xếp hạng các bundle có sẵn cho từng user; (b) sinh bundle mới cá nhân hóa. Bundle = nhóm game bán chung, thường giảm giá.
- Dữ liệu: chính bộ dữ liệu Steam Úc của ta — 88.310 user, 10.978 game, 902.967 lượt mua, 615 bundle, 87.565 lượt mua bundle. 33% user từng mua ít nhất một bundle. Chỉ ~25% game nằm trong bundle nhưng chiếm ~70% lượt mua.
- Phương pháp: BPR (Bayesian Personalized Ranking) trên phản hồi ngầm, dùng phân rã ma trận (MF) cho item; mô hình bundle tái dùng tham số của item, thêm số hạng tương quan giữa các game trong bundle và số hạng phạt/thưởng theo kích cỡ bundle. Sinh bundle bằng thuật toán tham lam (thêm/bớt/thay game).
- Thước đo: AUC (tỉ lệ cặp mà mô hình xếp mục đã mua cao hơn mục chưa mua); với sinh bundle: hạng trung bình và "đa dạng tổng hợp" (aggregate diversity).
- Chia dữ liệu: 70% train / 10% validation / 20% test; chọn mô hình tốt nhất trên validation, báo cáo trên test.
- Kết quả: mô hình đầy đủ (BR + N + C) AUC 0,903, cao hơn BPR thường 0,862. Với bundle "lạnh" AUC 0,847. Bundle thật có xu hướng gồm các game gần nhau (cùng series, cùng kiểu), tức đa dạng bị "phạt".
- Dùng được cho đồ án:
  - Số liệu mô tả dữ liệu để đối chiếu với EDA của ta (88.310 user là con số của file `australian_users_items`).
  - Cảnh báo dữ liệu lệch long-tail: lấy mẫu âm ngẫu nhiên thì thiên về game phổ biến, nên họ lấy mẫu âm có cùng phân bố độ phổ biến (liên quan GĐ6).
  - Ý tưởng gợi ý bundle cho GĐ10 và dùng `bundle_data.json.gz`.
- Ngoài môn: BPR và MF (chỉ để hiểu, không phải phương pháp chính của ta).

## Bài 2: Item Recommendation on Monotonic Behavior Chains (Wan, McAuley, RecSys 2018)
- Bài toán: nhiều loại phản hồi có thứ bậc (click → mua → review → recommend), loại mạnh hơn kéo theo loại yếu hơn ("monotonic chain"). Dùng cả phản hồi ngầm (dày, nhiễu) và rõ ràng (thưa, đáng tin) để gợi ý item.
- Dữ liệu: 5 bộ, trong đó Steam sau tiền xử lý còn 8.696 game, 24.110 user, 2.447.847 tương tác; chuỗi hành vi: mua (100%) → chơi (64%) → review (2,2%) → recommend (2,0%). Các bộ khác: YooChoose, Yelp, GoogleLocal, Goodreads (bộ mới).
- Phương pháp: chainRec, chấm điểm có ràng buộc đơn điệu giữa các giai đoạn và hàm mục tiêu tập trung vào giai đoạn cuối của chuỗi.
- Thước đo: AUC và NDCG (NDCG nhấn vào đầu danh sách).
- Baseline: itemPop, bprMF, WRMF, logMF, condMF, condTF, sliceTF...
- Kết quả trên Steam: itemPop (Most Popular) AUC 0,955 và NDCG 0,318; chainRec 0,968 và 0,323. Tức baseline phổ biến **rất mạnh** trên Steam, mô hình tốt nhất chỉ hơn một chút.
- Dùng được cho đồ án:
  - Có thể mô hình hóa tín hiệu: sở hữu → có chơi (`playtime_forever > 0`) → review → `recommend`. Đúng với dữ liệu của ta (0 phút = chưa mở game).
  - Dùng NDCG như thước đo chính, giải thích được "vì sao NDCG mà không chỉ Precision".
  - Kỳ vọng thực tế: đánh bại Most Popular trên Steam là khó, đừng hứa quá trong báo cáo.
- Ngoài môn: chainRec, BPR, WRMF.

## Bài 3: Self-Attentive Sequential Recommendation (Kang, McAuley, ICDM 2018, mô hình SASRec)
- Bài toán: gợi ý tuần tự — dựa trên các hành động gần đây của user (theo thứ tự thời gian) để đoán item kế tiếp.
- Dữ liệu: 4 bộ (Amazon Beauty, Amazon Games, MovieLens-1M, Steam). Steam ở đây là bộ **khác** với bộ Úc của ta: 2.567.538 user, 15.474 game, 7.793.069 review tiếng Anh (10/2010–1/2018), tức file `steam_reviews.json.gz` (tùy chọn, 1,3 GB). Sau tiền xử lý còn 334.730 user, 13.047 game, 3,7 triệu hành động.
- Phương pháp: SASRec dùng cơ chế tự chú ý (self-attention) để chọn những item nào trong lịch sử là "liên quan" khi đoán item kế tiếp. Nằm giữa chuỗi Markov (chỉ nhìn vài hành động cuối) và RNN (nhìn cả lịch sử).
- Thước đo: Hit@10 và NDCG@10. Mỗi user có một item test nên Hit@10 tương đương Recall@10. Cách chấm: với mỗi user chỉ xếp hạng item đúng cùng **100 item âm lấy ngẫu nhiên**, không xếp hạng trên toàn bộ game.
- Baseline: PopRec (Most Popular), BPR, FMC, FPMC, TransRec, GRU4Rec, Caser...
- Kết quả trên Steam: PopRec Hit@10 0,717 và NDCG@10 0,454; SASRec 0,873 và 0,631.
- Dùng được cho đồ án:
  - Dữ liệu này có thời điểm review nên chia train/test theo thời gian được; bộ Úc của ta không có. Dùng cho GĐ10 (gợi ý tuần tự).
  - **Cẩn thận so sánh số:** vì chỉ xếp hạng 101 mục, Hit@10 của họ cao (PopRec đã 0,717). Nếu ta xếp hạng trên toàn bộ ~10 nghìn game thì Hit@10 sẽ thấp hơn nhiều. Không đem số của họ so trực tiếp với số của ta; báo cáo phải nói rõ cách chấm của mình.
  - Thước đo Hit@10 và NDCG@10 trùng với bộ đánh giá ta sẽ viết ở GĐ4.
- Ngoài môn: SASRec, attention, RNN.

