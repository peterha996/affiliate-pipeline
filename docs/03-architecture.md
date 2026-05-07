# Kiến trúc, Công nghệ & Data Model
**Ngày:** 2026-05-07
**Trạng thái:** Confirmed

## Kiến trúc tổng quan (3 tầng)

```
┌──────────────────────────────────────────────────────┐
│                    BẠN (Admin)                        │
│                      Telegram                         │
└──────────────────────┬───────────────────────────────┘
                       │
┌──────────────────────▼───────────────────────────────┐
│              TẦNG GIAO DIỆN (Telegram Bot)            │
│  python-telegram-bot                                  │
│  /new_link  /review  /schedule  /history  /help       │
└──────────────────────┬───────────────────────────────┘
                       │
┌──────────────────────▼───────────────────────────────┐
│              TẦNG LOGIC (Core Pipeline)               │
│                                                       │
│  Product Crawler  →  Content Generator  →  Image Gen  │
│  (Shopee info)       (LLM viết bài)       (AI tạo ảnh)│
│                                                       │
│  Review Manager  →  Scheduler  →  Publisher           │
│  (duyệt bài)        (hẹn giờ)     (FB + Threads)     │
└──────────────────────┬───────────────────────────────┘
                       │
┌──────────────────────▼───────────────────────────────┐
│              TẦNG DỮ LIỆU (SQLite)                    │
│  Product  │  Post  │  Schedule  │  Config             │
│              data/pipeline.db                         │
└──────────────────────────────────────────────────────┘
```

## Thành phần hệ thống

| Thành phần | Nhiệm vụ |
|-----------|----------|
| Telegram Bot | Nhận lệnh, gửi bài duyệt, quản lý qua chat |
| Product Crawler | Lấy thông tin SP từ link Shopee (httpx + BS4 + Selenium fallback) |
| Content Generator | Viết bài review bằng LLM, giọng cá nhân gần gũi |
| Image Generator | Tạo ảnh lifestyle + banner có SP trong bối cảnh |
| Review Manager | Luồng duyệt: gửi bài → chờ duyệt → approve/reject/sửa |
| Scheduler | Quản lý lịch đăng, check bài quá hạn khi khởi động bot |
| Publisher | Đăng bài lên FB Page (API) + copy bài gửi Telegram (Threads fallback) |

## Data Model

```sql
Product (id, shopee_url, affiliate_url, name, price, description, specs JSON, rating, images JSON, crawled_at, created_at)
Post    (id, product_id FK, content, images JSON, status, scheduled_at, fb_post_id, threads_post_id, published_at, review_notes, created_at)
Config  (key PK, value, updated_at)
```

Post.status: `draft → pending_review → approved → scheduled → published`
                                          ↘ rejected

## Công nghệ

| Lớp | Công nghệ | Ghi chú |
|-----|-----------|---------|
| Ngôn ngữ | Python 3.12+ | |
| Bot | python-telegram-bot | Async |
| ORM | SQLAlchemy + SQLite | 1 dòng config đổi DB |
| Crawl | httpx + BeautifulSoup + Selenium | |
| LLM viết bài | Claude Haiku (mặc định) | Đổi được qua config |
| LLM crawl | GPT-4o-mini (mặc định) | Đổi được qua config |
| Tạo ảnh | Replicate SD (mặc định) | Đổi được qua config |
| Scheduling | APScheduler | |
| FB API | facebook-sdk / requests | |
| Threads | Fallback: copy bài gửi Telegram | API còn hạn chế |

## AI Provider Pattern (đổi model = đổi config)

```python
# interface
class AIProvider:
    def generate_text(self, prompt: str) -> str
    def generate_image(self, prompt: str) -> Image
    def extract_product_info(self, url: str) -> ProductInfo

# adapters: ClaudeAdapter, OpenAIAdapter, GeminiAdapter, ReplicateAdapter...
```

Config (`.env`):
```
LLM_WRITER=claude-haiku
LLM_CRAWLER=gpt-4o-mini
IMAGE_GEN=replicate-sd
```

## Đánh đổi & Rủi ro

| Rủi ro | Mức | Giảm thiểu |
|--------|-----|-----------|
| Shopee chặn crawl | Cao | Selenium + rate limit + cache SP |
| Threads API hạn chế | Cao | Phase 1: gửi bài về Telegram để đăng thủ công |
| Máy tắt bỏ lỡ lịch | Vừa | Khi start bot, check & đăng bài quá hạn |
| Chi phí API tăng | Thấp | Track usage, set monthly cap |
