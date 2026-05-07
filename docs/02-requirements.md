# Yêu cầu chức năng & phi chức năng
**Ngày:** 2026-05-07
**Trạng thái:** Confirmed

## Actors

| Actor | Mô tả |
|-------|-------|
| Admin (bạn) | Người duy nhất dùng hệ thống. Gửi link SP, duyệt bài, cấu hình lịch đăng. |
| Bot Telegram | Giao diện chính để tương tác với hệ thống. |
| Facebook Page API | Nơi bot đăng bài lên page. |
| Threads API | Nơi bot đăng bài lên Threads cá nhân. |

## Yêu cầu chức năng

### Nhóm A: Đầu vào — Xử lý sản phẩm
- **A1.** Nhận link Shopee Affiliate từ người dùng qua Telegram.
- **A2.** Tự động crawl/truy xuất thông tin sản phẩm từ link (tên SP, giá, mô tả, hình ảnh gốc, đánh giá).
- **A3.** Lưu thông tin sản phẩm vào database local để tái sử dụng.

### Nhóm B: Sinh nội dung — Viết bài + Tạo ảnh
- **B1.** AI viết bài review giọng văn cá nhân, gần gũi, dựa trên thông tin sản phẩm đã crawl.
- **B2.** AI tạo ảnh cho bài viết (kết hợp: ảnh lifestyle có sản phẩm + ảnh banner/thumbnail). Ít nhất 1 ảnh/bài.
- **B3.** Tự động chèn link affiliate vào vị trí phù hợp trong bài.
- **B4.** Người dùng có thể yêu cầu chỉnh sửa bài/ảnh.

### Nhóm C: Duyệt bài — Review & Approve
- **C1.** Bot gửi bản nháp (bài viết + ảnh) về Telegram cho người dùng duyệt.
- **C2.** Người dùng duyệt: ✅ Duyệt / ❌ Từ chối / ✏️ Yêu cầu sửa.
- **C3.** Sau khi duyệt, bài chuyển vào hàng đợi chờ đăng.

### Nhóm D: Đăng bài — Publishing
- **D1.** Đăng bài (text + ảnh + link) lên Facebook Page.
- **D2.** Đăng bài lên Threads cá nhân.
- **D3.** Hẹn lịch đăng: chọn ngày giờ cụ thể cho từng bài.
- **D4.** Xem danh sách bài đã đăng, bài chờ đăng.

### Nhóm E: Quản lý — Management
- **E1.** Xem lịch sử sản phẩm, bài viết đã tạo.
- **E2.** Hỗ trợ batch: gửi nhiều link, hệ thống xử lý tuần tự.

## Yêu cầu phi chức năng

| # | Yêu cầu | Ghi chú |
|---|---------|---------|
| P1 | Chạy trên Windows, không cần server 24/7 | Khởi động bot khi cần |
| P2 | Chi phí API thấp nhất có thể | Model rẻ cho việc đơn giản, model mạnh cho việc quan trọng |
| P3 | Tương tác qua Telegram | Không cần web/app |
| P4 | Giọng văn tự nhiên như người thật | Tránh bị phát hiện AI-generated |
| P5 | Ảnh đẹp, phù hợp bối cảnh Việt Nam | Setup góc làm việc, nhà cửa VN |
| P6 | Code Python, cấu trúc rõ ràng | Dễ bảo trì, dễ mở rộng sau |

## Giới hạn phạm vi (MVP Phase 1)

| Làm | Chưa làm |
|-----|----------|
| 1 Page FB + 1 Threads cá nhân | Nhiều page / nhiều tài khoản |
| Xử lý link Shopee Affiliate | Các nền tảng affiliate khác |
| Bot Telegram là giao diện duy nhất | Web app, mobile app |
| Chạy trên máy cá nhân, manual start | Cloud hosting, chạy 24/7 |
| Đăng theo lịch hẹn sẵn | Auto-posting real-time |
| 1 người dùng | Multi-user, phân quyền |
| Tiếng Việt | Ngôn ngữ khác |

## Quyết định kiến trúc ban đầu

| Vấn đề | Quyết định | Lý do |
|--------|-----------|-------|
| Database | SQLite (local file) | Đơn giản, không cần cài service, dễ backup |
| Kiến trúc | 3 tầng (Bot / Logic / DB) | Dễ mở rộng lên cloud/web app sau này |
| Mở rộng lên cloud | Docker + PostgreSQL | Đổi DB chỉ cần sửa 1 config |
