# Báo cáo & Phiếu phát hành v2 · Lab Day 28 (Buổi 13)

- **MSHV:** 2A202603793
- **Họ và tên:** Đỗ Minh Thành
- **Lớp (L3/L4):** L3

## 1. Dự đoán

Điền 5 dự đoán **trước khi** chạy `python run.py all` (kiểm tra bằng `python run.py check CP0`):

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Bộ nhận thức `det-v2` có độ trễ trung bình ~27 ms (nhỏ hơn ngân sách 33,3 ms ở 30 Hz). Khi phát lại theo thời gian thực trên cảnh đông người, tỷ lệ rớt khung có bằng 0 % không? | Có. Dù độ trễ trung bình thấp hơn 33,3 ms, một số khung hình vẫn có thể vượt ngân sách do biến động tải và cảnh đông người, nên tỷ lệ rớt khung khó bằng 0 %. |
| 2 | Planner `EgoMLP` chỉ đọc lịch sử tốc độ 1,5 s qua của chính robot (không nhìn vật cản) sẽ xếp hạng cao hay thấp trên sai số L2 vòng hở? Và chuyện gì xảy ra khi cho tự cầm lái vòng kín? | EgoMLP có thể xếp hạng cao trên L2 vòng hở nhờ bắt chước tốt quỹ đạo tốc độ trong log, nhưng khi tự lái vòng kín sẽ dễ thất bại vì không quan sát vật cản và sai lệch trạng thái tích lũy. |
| 3 | Nếu giữ nguyên chuyển động đã ghi của xe bám đuôi trong log (phát lại không phản ứng), planner an toàn phanh sớm trước người đi bộ sẽ gặp hiện tượng gì? | Phát lại cứng xe bám đuôi có thể tạo va chạm đuôi giả khi planner phanh sớm, vì xe phía sau vẫn giữ nguyên chuyển động đã ghi và không phản ứng. |
| 4 | Chạy thử 30 lượt đêm mưa không xảy ra va chạm nào (`0/30`): có đủ bằng chứng kết luận xác suất va chạm dưới 1 % ở mức tin cậy 95 % không? | Không. Với 0/30 lượt lỗi, cận trên 95 % theo quy tắc ba xấp xỉ 10 %, nên chưa đủ bằng chứng để kết luận xác suất va chạm dưới 1 %. |
| 5 | Khi huấn luyện bù dữ liệu vòng kín bằng thuật toán DAgger (`PercMLP_plus`), sai số L2 vòng hở so với nhật ký người lái sẽ giảm (tốt hơn) hay tăng (kém hơn) so với `PercMLP`? | Mình dự đoán sai số L2 vòng hở của PercMLP_plus sẽ tăng so với PercMLP, vì DAgger bổ sung các trạng thái phục hồi ngoài phân phối log người lái ban đầu và có thể đánh đổi độ khớp vòng hở để cải thiện vòng kín. |

## 2. Phát lại nhật ký và kiểm toán lát cắt (CP1 · Chặng 1 của Phiếu phát hành)

- Trường còn thiếu trong thẻ kê khai lỗi (`incomplete_manifest`): `calib_id` — hậu quả nếu thiếu trường này: không truy được bản hiệu chuẩn cảm biến đã dùng khi chạy, nên không tái lập được đúng kết quả phát lại và không phân biệt được lỗi do mô hình hay do hiệu chuẩn
- Độ trễ trung bình của `det-v2` = 26,36 ms, nhưng tỷ lệ rớt khung thời gian thực `v2_frame_drop_rate` = 12 % (0,12; `v1` là 0 %).
- Lát cắt bị suy giảm trên `det-v2`: `day_occluded` (ban ngày, bị che khuất) (mức thay đổi Recall = −0,068; trong khi trung bình các lát cắt vẫn +0,112 nên dễ bị che mất).

## 3. Vòng hở so với Vòng kín (CP2 · Chặng 2)

- Hạng 1 vòng hở (L2 thấp nhất): `EgoMLP` (`ADE` = 0,0319 m) · Hạng 1 vòng kín: `PercMLP_plus` (`score` = 1,0).
- Hệ số tương quan hạng Spearman `spearman_goodness_corr` = −0,2. Giải thích cơ chế shortcut của `EgoMLP` và lệch phân phối trạng thái (*covariate shift*) của `PercMLP` (đối chiếu `results/fig_cp2_open_vs_closed.png`): `EgoMLP` chỉ đọc lịch sử tốc độ của chính robot. Trên log, tốc độ kế tiếp bám sát đà tốc độ cũ nên L2 rất thấp; khi tự lái nó không thấy vật cản, chỉ tự giảm tốc dần do thiên lệch của log phanh, nên đứng thứ 3 vòng kín (`score` 0,728, va chạm 11,7 %). `PercMLP` học bắt chước từ log êm nên trần phanh chỉ 0,68 m/s²; khi vòng kín đưa robot vào trạng thái cắt ngang sát (ít có trong log), nó phanh không đủ (`score` 0,59, va chạm 26,7 %). Hai thứ hạng gần như ngược nhau (người thắng bị đảo).

## 4. Kịch bản và Tác nhân phản ứng (CP3 · Chặng 4–5)

- Số va chạm đuôi giả được loại bỏ khi chuyển từ `replay` sang `reactive`: 59 (`replay`: 59/60 va chạm đuôi; `reactive`: 0) lượt.
- Độ bao phủ miền vận hành của 90 đoạn log tự nhiên: 9 / 20 ô (`coverage_ratio` = 0,45).
- Tỷ lệ ô va chạm trên lưới cắt ngang 30 biến thể: `PercMLP` = 100 % (1,0) so với `PercMLP_plus` = 0 % (0,0) (`results/fig_cp3_cutin_grid.png`).

## 5. Thống kê Wilson, Oracle Substitution và Cổng phát hành (CP4–CP5 · Chặng 3, 6 và 7)

- Khoảng tin cậy Wilson 95 % trên 60 kịch bản ghép cặp: `v1` = 0,85 [0,739; 0,919], `v2_monolith` = 0,517 [0,393; 0,638], `v2_staged_patch` = 0,983 [0,911; 0,997]; khoảng **Scene-Cluster Bootstrap 95 %** của `v2_staged_patch` = [0,95; 1,0]; số cặp bất đồng (`discordant_pairs`) = 10 (chỉ `v1` đạt: 1, chỉ bản vá đạt: 9; cả hai đạt: 50; cả hai trượt: 0).
- Cận trên xác suất va chạm khi 0/30 lượt lỗi (`rule_of_three_upper_bound`) = 9,5 % (0,095).
- Kết quả **Oracle Substitution** trên dữ liệu MSHV của bạn: nút thắt số 1 là khối **nhận thức (perception)** (mức tăng thành công +0,333 (so với planner +0,083, độ trễ −0,05)).
- Tham số **lá chắn an toàn (`tune_safety_shield`)** bọc `PercMLP`: `shield_ttc_s` = 1,1 s, `shield_brake` = 1,6 m/s² → tỷ lệ va chạm trên 36 kịch bản kiểm tra tách riêng (*held-out*) giảm xuống 0,0 (0/36) (điểm vòng kín = 1,0).
- **Quyết định cuối cùng của Cổng phát hành 6 quy tắc (`results/release_sheet.json`):**
  - `v2_monolith`: quyết định = **ROLLBACK**, các quy tắc bị chặn = `R2_realtime_latency`, `R3_slice_non_regression`, `R4_closed_loop_wilson`, `R5_scenario_grid_safety`, `R6_latency_robustness`.
  - `v2_dagger_only`: quyết định = **HOLD**, các quy tắc bị chặn = `R2_realtime_latency`, `R3_slice_non_regression`, `R4_closed_loop_wilson`, `R6_latency_robustness`.
  - `v2_staged_patch`: quyết định = **PROMOTE**, các quy tắc bị chặn = không có (lưu ý: tỷ lệ rớt khung 0,005 và mức suy giảm lát cắt −0,005 của ứng viên này là giá trị khai báo sẵn trong `candidates.json` của bộ dữ liệu, không phải mình đo).
  - Phương án được chọn triển khai `selected_candidate` = `v2_staged_patch` (`action` = `PROMOTE`).
- Đường cong `latency_stress_curve` trong `results/cp5_release_gate.json` (thành công của `v1`, `v2` chưa vá và `v2` đã vá ở `0 / 100 / 200 ms`) bạn đo được là: `v1` = 0,85 / 0,85 / 0,85; `v2` chưa vá = 0,60 / 0,60 / 0,60; `v2` đã vá = 0,983 / 0,983 / 0,983. Đường cong này phẳng hay có tụt, và vì sao (gợi ý: so với độ trễ nhận diện và việc bỏ sót vật cản)? Phẳng hoàn toàn. Mình kiểm lại ở 0 và 200 ms: mọi lượt thất bại đều là lượt bỏ sót vật cản (`v1` 9/9, `v2` chưa vá 24/24, `v2` đã vá 1/1). Đã không nhìn thấy vật cản thì thêm trễ lệnh cũng không đổi kết cục; còn các lượt nhìn thấy vật cản vẫn đủ biên phanh khi trễ thêm 200 ms. Quy tắc `R6` đạt có đủ để kết luận hệ thống chịu được độ trễ lớn hơn không? Không. `R6` chỉ cho biết ở mức trễ 200 ms, trên 60 kịch bản này, chưa có lượt nào đổi kết cục. Nó không nói gì về độ trễ lớn hơn, tốc độ cao hơn hay khoảng hở sát hơn.
- Bốn lỗi cài sẵn `B1`, `B2`, `B3`, `B4` đã sửa ở đâu và nếu để sót sẽ làm sai lệch phiếu phát hành thế nào? `B1` ở `starter/replay.py` (`realtime_drop_rate`): so độ trễ *trung bình* với ngân sách nên ra 0 %; đúng phải là tỷ lệ khung vượt ngân sách. Để sót thì `v2_monolith` và `v2_dagger_only` lọt qua `R2`. `B2` ở `starter/open_vs_closed.py` (`closed_loop_score`): va chạm chỉ bị trừ 0,25 thay vì về 0, làm điểm vòng kín của planner hay va chạm cao giả. `B3` ở `starter/diagnosis.py` (`rule_of_three_upper_bound`): trả 0,0, tức tuyên bố rủi ro bằng không sau 0/30. `B4` ở `starter/release_gate.py` (`stress_degradation_drop`): sai dấu, suy giảm do trễ hiện thành số âm (trên dữ liệu này đường cong phẳng nên chưa lộ).

## 6. Đối chiếu dự đoán, giải thích và lộ trình khắc phục

- Đối chiếu 5 dự đoán ở mục 1 với kết quả sau khi chạy `python run.py all` (dự đoán nào đúng, nào lệch, và vì sao, dựa trên số đo từ dữ liệu `MSHV` của bạn): (1) Đúng: rớt khung 12 % dù trung bình 26,36 ms. (2) Đúng phần lớn: `EgoMLP` hạng 1 vòng hở (ADE 0,032) và tụt hạng 3 vòng kín (va chạm 11,7 %), nhưng vẫn hơn `PercMLP` (0,728 so với 0,59) nên chữ "thất bại" chỉ đúng một phần. (3) Đúng: 59/60 va chạm đuôi giả, `reactive` 0. (4) Đúng: cận trên 9,5 %, lớn hơn nhiều so với 1 %. (5) **Sai**: ADE của `PercMLP_plus` *giảm* (0,640 so với 0,942) và vòng kín cũng tốt lên (0,59 → 1,0). Một cách giải thích (mình chưa kiểm chứng riêng): trần phanh 0,68 m/s² khiến `PercMLP` lệch cả so với log, còn `PercMLP_plus` phanh sát theo khoảng hở hơn; dữ liệu này không cho thấy sự đánh đổi mình dự đoán.
- Giải thích vì sao phát lại cứng (`replay`) có thể loại nhầm cả planner an toàn, và giới hạn lực phanh của `PercMLP` ảnh hưởng thế nào đến kết quả: Phát lại cứng cho xe phía sau chạy đúng quỹ đạo đã ghi. Planner an toàn phanh sớm hơn người lái trong log thì bị xe đó đâm vào đuôi, dù ngoài đời người phía sau sẽ phản ứng: ở đây `SafeRule` bị 59/60 va chạm ở `replay` và 0 ở `reactive`. `PercMLP` bị chặn phanh ở 0,68 m/s² (log êm hiếm khi phanh mạnh hơn) nên trượt cả 30/30 ô lưới cắt ngang; lá chắn (`ttc` 1,1 s, phanh 1,6 m/s²) đưa va chạm trên tập held-out về 0.
- Giải thích vì sao 90 đoạn log tự nhiên chỉ phủ chưa tới nửa miền vận hành, và ý nghĩa của số cặp bất đồng (`discordant_pairs`): Log tự nhiên dồn vào các tình huống thường gặp; khoảng hở sát và tốc độ cao hiếm khi xảy ra nên nhiều ô trống (11/20). Tăng số đoạn log cùng kiểu không lấp được các ô đó, phải dựng thêm bằng mô phỏng hoặc thu có chủ đích. `discordant_pairs` = 10 là số kịch bản mà `v1` và bản vá cho kết quả khác nhau; chỉ các cặp này mang thông tin về hơn kém (9 nghiêng về bản vá, 1 về `v1`, lợi ròng +13,3 %). 10 cặp là ít, chưa nên kết luận mạnh.
- Lộ trình khắc phục đề xuất trước lần phát hành tiếp theo (cần thu thêm dữ liệu lát cắt nào, chạy thử song song ở chế độ bóng *shadow mode* ra sao, và khi nào mới cần lo về độ trễ truyền lệnh): (a) Thu thêm lát cắt `day_occluded` (người đi bộ/xe đạp bị che) và các ca bỏ sót còn lại; lấp 11 ô trống, ưu tiên khoảng hở sát và tốc độ cao. (b) Chạy shadow mode: `v2_staged_patch` nhận cùng đầu vào với `v1` nhưng không điều khiển; ghi các khung hai bản bất đồng, tỷ lệ rớt khung đo thật và ca bỏ sót theo lát cắt; chỉ mở dần khi rớt khung ≤ 2 % và không lát cắt nào tụt quá 0,02. (c) Độ trễ truyền lệnh chỉ thành ưu tiên khi bỏ sót đã thấp mà thử stress bắt đầu tụt, hoặc khi đổi tốc độ, phần cứng hay mạng; lúc đó thử cả mức trên 200 ms.
