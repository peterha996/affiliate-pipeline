# Milestones, Tasks & Ước lượng
**Ngày:** 2026-05-07
**Trạng thái:** Confirmed

## Tổng quan

```
M0: Khởi tạo dự án     [1-2 ngày]
M1: Crawl sản phẩm     [2-3 ngày]
M2: Sinh nội dung      [3-4 ngày]
M3: Telegram Bot       [3-4 ngày]
M4: Đăng bài           [2-3 ngày]
                        ─────────
                        ~12-16 ngày
```

## M0: Khởi tạo dự án `BẮT BUỘC`

| # | Task | Mô tả | Phụ thuộc |
|---|------|-------|-----------|
| 0.1 | Cấu trúc thư mục | Tạo `src/`, `data/`, `output/`, `tests/`, `config/` | - |
| 0.2 | Virtual env + dependencies | `requirements.txt`, `pyproject.toml` | 0.1 |
| 0.3 | SQLAlchemy models | Product, Post, Config | 0.1 |
| 0.4 | Config loader | Đọc `.env` + `config.yaml` | 0.1 |
| 0.5 | Logger setup | Log ra file + console | 0.1 |

## M1: Crawl sản phẩm Shopee `CAO`

| # | Task | Mô tả | Phụ thuộc |
|---|------|-------|-----------|
| 1.1 | HTTP fetcher | Gửi request lấy HTML trang Shopee | M0 |
| 1.2 | HTML parser | Trích xuất tên, giá, mô tả, ảnh, đánh giá | 1.1 |
| 1.3 | Selenium fallback | Khi Shopee chặn HTTP, dùng browser thật | 1.2 |
| 1.4 | Product service | Orchestrator: nhận URL → crawl → lưu DB | 1.2, 0.3 |

## M2: Sinh nội dung `CAO`

| # | Task | Mô tả | Phụ thuộc |
|---|------|-------|-----------|
| 2.1 | AIProvider interface | Base class + factory theo config | M0 |
| 2.2 | Claude adapter | Implement viết bài bằng Claude Haiku | 2.1 |
| 2.3 | OpenAI adapter | Implement cho GPT-4o-mini (crawl) | 2.1 |
| 2.4 | Replicate adapter | Implement tạo ảnh qua Replicate SD | 2.1 |
| 2.5 | Content generator | Prompt template + gọi LLM + chèn link | 2.2, M1 |
| 2.6 | Image generator | Prompt template ảnh + gọi API + save output | 2.4, M1 |
| 2.7 | Post orchestrator | Nhận SP → gọi viết bài + tạo ảnh → lưu Post | 2.5, 2.6 |

## M3: Telegram Bot `CAO`

| # | Task | Mô tả | Phụ thuộc |
|---|------|-------|-----------|
| 3.1 | Bot skeleton | Khởi tạo bot, xác thực token | M0 |
| 3.2 | `/new_link` handler | Nhận link → gọi pipeline → trả bài duyệt | M2 |
| 3.3 | `/review` handler | Hiện danh sách bài chờ duyệt + inline keyboard | M2 |
| 3.4 | Duyệt bài flow | Xử lý ✅ ❌ ✏️ + callback từ inline button | 3.3 |
| 3.5 | `/batch` handler | Nhận nhiều link, xử lý tuần tự, báo tiến độ | 3.2 |
| 3.6 | `/history`, `/products`, `/help` | Các lệnh quản lý | M2 |

## M4: Đăng bài `TRUNG BÌNH`

| # | Task | Mô tả | Phụ thuộc |
|---|------|-------|-----------|
| 4.1 | Facebook publisher | Đăng text + ảnh + link lên Page | M0 |
| 4.2 | Scheduler service | Nhận lịch, lưu scheduled_at, poll/trigger | M0 |
| 4.3 | Threads fallback | Copy bài + ảnh gửi Telegram để tự đăng | M0 |
| 4.4 | `/schedule` handler | Lệnh xem & quản lý lịch đăng | 4.2, M3 |
| 4.5 | Startup check | Khi bot start, đăng bài quá hạn | 4.1, 4.2 |

## Critical Path

```
M0 ──→ M1 ──→ M2 ──→ M3 ──→ M4
```

## MVP tối thiểu (sau M3)

Sau M3 đã dùng được:
- Gửi link → nhận bài viết + ảnh về Telegram
- Duyệt bài, yêu cầu sửa
- Tự đăng thủ công lên FB/Threads

M4 tự động hóa khâu đăng, làm sau.
