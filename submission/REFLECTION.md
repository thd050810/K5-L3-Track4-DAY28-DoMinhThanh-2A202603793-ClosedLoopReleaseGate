# Phản tư và khai báo sử dụng AI · Lab Day 28 (Buổi 13)

## 1. Khai báo sử dụng công cụ AI

- Công cụ đã dùng (ghi `Không sử dụng` nếu tự làm hoàn toàn): Claude Code (Claude Sonnet 5.5).
- Mục đích sử dụng: đọc repo, điền `MSHV.txt`, soạn phần còn lại của báo cáo (mục 2–6) và file khai báo này

## 2. Kiểm chứng độc lập

- Nêu ít nhất một kết quả hoặc quy tắc cổng bạn đã tự kiểm chứng bằng số đo / kiểm thử đơn vị (nếu AI từng gợi ý sai, nêu rõ chỗ sai và cách phát hiện): quy tắc `R2_realtime_latency`: đếm trực tiếp trên dữ liệu, không gọi hàm `realtime_drop_rate` trong `starter/`, có 36/300 khung `det-v2` vượt 33,3 ms = 12 %, trong khi độ trễ trung bình chỉ 26,36 ms; khớp với kết quả pipeline. Đây là lỗi `B1`: so độ trễ trung bình với ngân sách sẽ ra 0 %. (Phép đếm này do Claude chạy, tôi chưa tự chạy lại.)
