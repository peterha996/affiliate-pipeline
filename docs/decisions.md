# Decision Log
**Ngày:** 2026-05-07

| # | Ngày | Quyết định | Lý do |
|---|------|-----------|-------|
| 1 | 2026-05-07 | Chọn Option B: Claude Haiku viết bài + Replicate SD tạo ảnh | Cân bằng chất lượng/chi phí, dễ đổi sau |
| 2 | 2026-05-07 | SQLite local thay vì PostgreSQL | Đơn giản, không cần service, dễ backup, 1 dòng đổi DB sau |
| 3 | 2026-05-07 | Kiến trúc 3 tầng (Bot / Logic / DB) | Dễ mở rộng lên web app hoặc cloud hosting sau |
| 4 | 2026-05-07 | Bot Telegram là giao diện duy nhất | Không cần app phức tạp, Telegram miễn phí, dễ dùng |
| 5 | 2026-05-07 | AI Provider Pattern (interface + adapter) | Đổi model = sửa 1 dòng config, không đụng code |
| 6 | 2026-05-07 | Threads: copy bài gửi Telegram (không auto-post) | Threads API còn hạn chế, tránh rủi ro bị chặn |
| 7 | 2026-05-07 | Chạy manual, không 24/7; startup check bài quá hạn | Phù hợp máy cá nhân, chi phí = 0 |
