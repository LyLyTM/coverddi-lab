# coverddi-lab

Mô hình đồ chơi chính xác (exact toy models) quanh các số headline của
COVER-DDI — đánh giá LLM kiểm chứng tương tác thuốc–thuốc (DDI) phân tầng
theo độ phủ của đồ thị tri thức.

**English summary:** Exact, standard-library-only toy models around the
headline numbers of arXiv:2612.40359 (COVER-DDI: 931 label-audited drug
pairs, four DrugBank coverage regimes, ten methods, five LLMs, and a
regime-only rule reaching held-out MCC 0.543). Regime-prior algebra,
pooling/Simpson effects, abstention arithmetic and inference bounds;
no reproduction of the benchmark, methods, LLMs or measurements.

## Nguồn số liệu

Chỉ đọc abstract của arXiv:2612.40359, "COVER-DDI: A Coverage-Stratified
Evaluation of LLM-Based Drug-Drug Interaction Verification" (Yao Li,
Zhuang Li, Minh-Vuong Nguyen, Mahsa Ghorbanali, Xikun Zhang, Fatemeh Shiri,
nộp 24/12/2026): benchmark 931 cặp thuốc đã kiểm tra nhãn, bốn regime độ
phủ DrugBank, đánh giá dự đoán và từ chối trả lời (abstention) trên mười
phương pháp và năm LLM; một luật chỉ dựa vào regime đạt MCC held-out
0,543, cho thấy điểm tổng hợp trộn khả năng phân biệt với prior nhãn phụ
thuộc độ phủ. Mọi thứ ngoài các số headline trên là hình thức hoá tự
dựng; cỡ mẫu held-out thật không có trong abstract nên mọi suy luận theo
n đều ghi rõ là kịch bản.

## Phát hiện chính (kiểm chứng bằng test + benchmark)

- **Toàn bộ MCC 0,543 có thể là prior spread thuần.** Hai regime bằng
  nhau với prior nhãn p và 1−p, luật regime-only dự đoán nhãn đa số:
  MCC = 2p − 1 chính xác. Vậy headline tương đương p = 1543/2000 =
  0,7715 — một luật không phân biệt được cặp thuốc nào trong regime vẫn
  đạt đúng số đó nếu prior hai phía lệch tới mức ấy. Bốn regime đều
  nhau với prior cách đều 1/2 ± d/2, ±3d/2 cho MCC = 2d và accuracy
  1/2 + d: MCC 0,543 tương đương d = 0,2715, prior
  0,907/0,636/0,364/0,093. Census lưới: 46/101 mức spread hai regime và
  17/91 mức graded bốn regime đã chạm MCC ≥ 0,543 với phân biệt trong
  regime bằng 0.
- **Chỉ 16 luật regime-only tồn tại** (2⁴, trong đó 14 luật không tầm
  thường). "Luật chỉ dựa vào regime" là một họ cực nhỏ — MCC của nó đo
  độ lệch prior giữa các regime, không đo trí tuệ nào.
- **Gộp (pooling) tự chế MCC.** Predictor độc lập hoàn toàn với nhãn
  trong từng regime (MCC trong regime = 0) nhưng tỉ lệ dự đoán dương
  bằng prior của regime (7/8, 5/8, 3/8, 1/8) cho MCC gộp 0,3125 =
  5/16 chính xác; cùng predictor với tỉ lệ dự đoán 1/2 mọi regime cho
  MCC gộp 0. Khác biệt duy nhất là tỉ lệ dự đoán có bám theo prior hay
  không.
- **Trọng số regime pha loãng headline.** Cùng prior graded
  (7/8, 5/8, 3/8, 1/8) nhưng trọng số regime (4,3,2,1)/10 thay vì đều:
  MCC regime-only tụt 0,500 → 0,451 và prevalence tổng thành 5/8. Điểm
  tổng hợp phụ thuộc thành phần regime của tập đánh giá, không chỉ chất
  lượng phương pháp.
- **F1 không cần phân biệt.** Luôn dự đoán "có tương tác" cho
  F1 = 2π/(1+π) theo prevalence π: π = 1/2 cho 2/3, π = 7/10 cho
  14/17 ≈ 0,824, π = 4/5 cho 8/9 ≈ 0,889. Đọc ngược: F1 luôn-YES 0,864
  tương đương prevalence 54/71 ≈ 0,761.
- **Cùng độ nhạy/đặc hiệu, MCC vẫn chạy theo prevalence.**
  Sensitivity = specificity = 0,8 cho MCC 0,600 tại π = 1/2 nhưng chỉ
  0,545 tại π = 1/4 (gần đúng headline 0,543!) và 0,410 tại π = 1/10.
  So MCC giữa các regime có prior khác nhau mà không chỉnh prevalence
  là so cả hai thứ cùng lúc.
- **Abstention: accuracy trên phần đã trả lời không so trực tiếp được.**
  Accuracy tính abstention-là-sai = coverage × answered accuracy:
  trả lời 90% đúng trên 50% cặp chỉ còn 0,45 toàn tập — dưới đoán mò.
  Census lưới coverage × answered accuracy: chỉ 19/110 ô vượt 1/2 toàn
  tập. Nếu ép trả lời phần đã từ chối, lỗi toàn tập chỉ khoá được trong
  khoảng rộng đúng bằng tỉ lệ abstention (coverage 1/2, lỗi đã trả lời
  1/10 → lỗi toàn tập ∈ [0,05; 0,55]).
- **Đảo ngược làm tròn + suy luận.** MCC 0,543 nghĩa là giá trị thật
  trong [0,5425; 0,5435), prior hai regime tương đương trong
  [617/800; 3087/4000] = [0,77125; 0,77175]. MCC² = 0,294849; χ² =
  n·MCC² bằng 274,5 nếu n = 931 nhưng chỉ 68,7 nếu held-out là một phần
  tư (n = 233) — abstract không cho n held-out nên độ chắc của headline
  chưa khoá được: khoảng Fisher 95% là [0,496; 0,587] tại n = 931,
  [0,446; 0,628] tại n = 233. 931 = 49 × 19.
- **Quy mô đánh giá và winner's curse.** 931 cặp × 5 LLM = 4.655 lượt
  đánh giá mỗi phương pháp, 46.550 trên mười phương pháp, 50 ô
  phương pháp × LLM. Chọn ô tốt nhất trong 50 ô nhiễu thuần đã kỳ vọng
  z ≈ 2,80 — headline "phương pháp tốt nhất" cần hiệu chỉnh chọn lọc.
- **Nghịch lý Simpson cho accuracy.** Phương pháp A thắng B trong từng
  regime (9/10 > 8/10 và 6/10 > 5/10) vẫn thua gộp 69/110 ≈ 0,627 <
  17/22 ≈ 0,773 nếu hai phương pháp trả lời trên hỗn hợp regime khác
  nhau — đúng lý do phải so trên cùng tập cặp (shared cases) hoặc cùng
  coverage.

## Chạy

```bash
python3 -m unittest discover -s tests -v   # 30 test
python3 benchmarks/bench.py                # 8 bảng số liệu
```

Thư viện chuẩn thuần, số học hữu tỉ chính xác (`Fraction`) ở mọi chỗ
đại số cho phép.

## Giới hạn

Chỉ abstract được đọc: không tái lập benchmark 931 cặp, mười phương
pháp, năm LLM, prior thật của bốn regime hay bất kỳ số đo nào của bài
báo. Các prior/trọng số/coverage trong lab là kịch bản đồ chơi ghi rõ;
chúng cho thấy headline 0,543 *tương thích* với những cấu trúc prior
nào, không khẳng định cấu trúc thật của COVER-DDI. Việc đọc toàn văn để
đối chiếu prior từng regime, n held-out và điểm trong-regime là hướng
v0.2.
