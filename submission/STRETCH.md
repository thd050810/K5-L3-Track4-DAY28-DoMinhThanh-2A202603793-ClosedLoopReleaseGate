# STRETCH · ST1 + ST2 (Đỗ Minh Thành · 2A202603793)

Mã: `stretch/cluster_bootstrap.py`, `stretch/cem_hunter.py`. Kết quả thô: `stretch/st1_result.json`, `stretch/st2_result.json`. Chạy: `.venv/bin/python stretch/<file>.py`. Mã được Claude viết, tôi chỉ chạy lại và đọc số.

## ST1 · Bootstrap theo cụm cảnh (60 kịch bản → 15 cụm × 4)
Episode-bootstrap (coi 60 episode độc lập) vs `scene_cluster_bootstrap_ci` (CP4), 2000 lần lấy mẫu, seed 1.

| Bundle | p | CI episode (rộng) | CI cụm (rộng) |
|---|---|---|---|
| v1 SafeRule | 0.850 | [0.750, 0.933] (0.183) | [0.717, 0.950] (0.233) |
| v2_monolith | 0.517 | [0.400, 0.650] (0.250) | [0.417, 0.617] (0.200) |
| v2_patched | 0.983 | [0.950, 1.000] (0.050) | [0.950, 1.000] (0.050) |

Kết luận trung thực: giả thuyết "CI độc lập hẹp giả tạo" chỉ đúng với v1 (cụm rộng hơn 27 %). Với v2_monolith CI cụm lại *hẹp hơn*, v2_patched bằng nhau (gần như toàn thành công nên không còn phương sai). Với chỉ 15 cụm × 4 mẫu, ước lượng độ rộng cũng nhiễu; không đủ để khẳng định chung.

## ST2 · CEM săn lỗi `PercMLP_plus`
Không gian `(v_init, gap_cut, extra_delay_s)`; `t_cut`, `v_lead`, `gap_rear` cố định ở trung vị. Miền `v_init` 1.5–2.0, `gap_cut` 0.8–3.4 (rộng hơn dữ liệu 2.55–3.33 để có lỗi hiếm). "Trúng" = va chạm hoặc `min_ttc < 0.4 s`. Mỗi lần chạy đúng 120 lượt `run_episode` (6 vòng × 20, giữ 4 ưu tú theo `min_ttc` nhỏ nhất); 20 seed, so với Monte Carlo đều cùng ngân sách.

| Dải `extra_delay_s` | Phương pháp | Tỉ lệ trúng / 120 | Lượt đầu tiên trúng (TB) |
|---|---|---|---|
| 0–0.2 | CEM | 0.826 | 4.95 |
| 0–0.2 | MC | 0.072 | 17.25 |
| 0.4–0.8 | CEM | 0.906 | 2.60 |
| 0.4–0.8 | MC | 0.436 | 2.15 |

- Dải 0–0.2: CEM trúng gấp ~11× MC, tìm lỗi đầu tiên nhanh ~3.5× (chưa tới 5× của rubric).
- Dải 0.4–0.8: lỗi quá phổ biến nên MC cũng nhanh; CEM chỉ hơn ~2× về tỉ lệ trúng, không nhanh hơn ở lượt đầu.
- Tác động của trễ: quét tay 12 điểm lưới cho thấy `min_ttc` thấp nhất 0.32 s tại trễ 0, và va chạm (0.0) xuất hiện từ trễ 0.2; số điểm trúng 3→3→7 khi trễ 0→0.2→0.8. Vậy trong miền `gap_cut` mở rộng, trễ có ảnh hưởng; nhận xét "dải ≤0.2 phẳng" chỉ áp cho gap trong dữ liệu.
- Lưu ý: "tỉ lệ trúng" của CEM tính trên mọi lượt gọi, và các mẫu CEM tụ lại quanh một vùng nên số lỗi *khác biệt* tìm được ít hơn số trúng; tôi chưa đo độ đa dạng.
