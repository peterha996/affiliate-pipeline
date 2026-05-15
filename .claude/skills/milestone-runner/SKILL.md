# Milestone Runner

Triển khai các milestone M1→M4 của affiliate-pipeline. Skill này tự động nạp context từ CLAUDE.md, docs/plan, và codebase hiện có để triển khai đúng pattern dự án.

## Khi nào dùng

- Người dùng nói "làm M1", "triển khai milestone 1", "bắt đầu crawl", "implement crawler"
- Tương tự cho M2, M3, M4
- Người dùng nói "làm tiếp milestone tiếp theo"

## Cách hoạt động

### Bước 1: Nạp context

Đọc các file sau để nắm context (theo thứ tự):
1. `CLAUDE.md` — project overview, setup, architecture, constraints
2. `docs/04-plan.md` — task breakdown cho milestone cần làm
3. `src/models/` — data models hiện có
4. `src/utils/config.py` — config system
5. `src/main.py` — entry point hiện tại

### Bước 2: Xác định milestone

Phân tích xem milestone nào đang được yêu cầu. Mỗi milestone có các task con trong `docs/04-plan.md`.

### Bước 3: Triển khai từng task

Với mỗi task trong milestone:
1. **Đọc code hiện có** trong module tương ứng (`src/crawler/`, `src/generator/`, `src/bot/`, `src/publisher/`, `src/scheduler/`)
2. **Tạo file mới** theo đúng cấu trúc thư mục hiện có
3. **Import theo pattern**: luôn dùng absolute import từ `src.` (vd: `from src.models.product import Product`)
4. **Dùng config singleton**: `from src.utils.config import get_config` — không đọc config trực tiếp
5. **Dùng logger project**: `logging.getLogger("affiliate")` — không tạo logger mới
6. **Không viết docstring** thừa — code tự mô tả qua tên hàm/biến

### Pattern theo milestone

#### M1 — Crawler (`src/crawler/`)
- `fetcher.py` — HTTP fetcher dùng httpx + rate limiting
- `parser.py` — HTML parser dùng BeautifulSoup
- `fallback.py` — Selenium fallback khi bị chặn
- `service.py` — Orchestrator: URL → crawl → Product DB

Flow: `affiliate URL → resolve redirect → fetch page → parse fields → Product(name, price, ...) → session.add + commit`

#### M2 — Generator (`src/generator/`, `src/providers/`)
- `src/providers/interface.py` — `AIProvider` abstract base class
- `src/providers/claude.py` — Claude adapter (writer)
- `src/providers/openai.py` — OpenAI adapter (crawler/extractor)
- `src/providers/replicate.py` — Replicate adapter (image gen)
- `src/generator/content.py` — Prompt template + gọi LLM viết bài
- `src/generator/image.py` — Prompt template + gọi API tạo ảnh
- `src/generator/orchestrator.py` — SP → viết bài + tạo ảnh → Post

Interface pattern:
```python
from abc import ABC, abstractmethod

class AIProvider(ABC):
    @abstractmethod
    def generate_text(self, prompt: str) -> str: ...
    @abstractmethod
    def generate_image(self, prompt: str) -> Image: ...
    @abstractmethod
    def extract_product_info(self, url: str) -> ProductInfo: ...
```

#### M3 — Bot (`src/bot/`)
- `src/bot/app.py` — Khởi tạo `telegram.ext.Application`
- `src/bot/handlers/new_link.py` — `/new_link` → gọi pipeline
- `src/bot/handlers/review.py` — `/review` + inline keyboard duyệt
- `src/bot/handlers/batch.py` — `/batch` nhiều link
- `src/bot/handlers/misc.py` — `/history`, `/products`, `/help`
- `src/bot/conversations.py` — ConversationHandler flows nếu cần

#### M4 — Publisher & Scheduler (`src/publisher/`, `src/scheduler/`)
- `src/publisher/facebook.py` — Đăng bài lên FB Page
- `src/publisher/threads.py` — Copy bài gửi Telegram (fallback)
- `src/scheduler/service.py` — APScheduler-based, poll bài `approved` + `scheduled_at <= now`
- `src/scheduler/startup.py` — Check bài missed khi khởi động

### Bước 4: Cập nhật main.py

Sau mỗi milestone, cập nhật `src/main.py` để tích hợp module mới.

### Bước 5: Viết tests

Test pattern: `tests/<module>/test_<file>.py`. Dùng pytest, mock external API calls.

### Bước 6: Chạy verify

```bash
python -m pytest tests/ -xvs
python -m src.main  # smoke test
```

## Quy tắc quan trọng

1. **Không over-engineering** — code đúng task, không thêm abstraction chưa cần
2. **Không viết docstring** — trừ khi logic không hiển nhiên
3. **Một file = một trách nhiệm** — không nhồi nhiều class vào 1 file
4. **Absolute import từ `src.`** — không relative import (`..models`)
5. **Config qua `get_config()` singleton** — không hardcode
6. **Logger qua `logging.getLogger("affiliate")`** — không tự tạo
7. **SQLAlchemy session qua `get_session()`** từ `src.models.base`
8. **JSON columns dùng property getter/setter** — theo pattern của Product & Post
9. **Windows path dùng `pathlib.Path`** — không hardcode `/` hay `\`
10. **Rate limit + retry cho external API** — để tránh bị chặn
