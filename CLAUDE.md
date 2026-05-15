# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Automated affiliate content pipeline: accept Shopee Affiliate links via Telegram bot → crawl product info → AI writes reviews + generates images → review & approve → schedule & publish to Facebook Page / Threads. Single-user, runs on Windows, not 24/7.

## Setup & Commands

```bash
# Create venv and install
python -m venv .venv
.venv\Scripts\activate
pip install -e .

# Copy and fill in API keys
copy config\.env.example config\.env

# Run the bot
python -m src.main
# or via entry point:
affiliate-bot

# Run tests
pytest
pytest tests/path/to_test.py::test_name -xvs  # single test
```

## Architecture (3-tier)

```
Telegram Bot (python-telegram-bot)   ← Tầng Giao Diện
   ↓
Core Pipeline: Crawler → Content Generator + Image Generator → Review Manager → Scheduler → Publisher   ← Tầng Logic
   ↓
SQLite (SQLAlchemy ORM)              ← Tầng Dữ Liệu
```

- **`src/bot/`** — Telegram bot handlers & conversation flows (not implemented yet, M3)
- **`src/crawler/`** — Shopee product crawler: httpx + BeautifulSoup, Selenium as fallback (not implemented yet, M1)
- **`src/generator/`** — Content generator (LLM review writing) + image generator (AI images) (not implemented yet, M2)
- **`src/providers/`** — AI provider adapters (Claude, OpenAI, Replicate) implementing a shared `AIProvider` interface (not implemented yet, M2)
- **`src/publisher/`** — Facebook Page publisher + Threads fallback (not implemented yet, M4)
- **`src/scheduler/`** — APScheduler-based scheduling, startup check for missed posts (not implemented yet, M4)
- **`src/models/`** — SQLAlchemy models: `Product`, `Post`, `Config` (implemented, M0)
- **`src/utils/config.py`** — Reads `config/config.yaml` + `.env`, returns a `Config` dataclass singleton
- **`src/utils/logger.py`** — Rotating file + console logger, level from `LOG_LEVEL` env var

## Data Model

**Product**: `id`, `shopee_url`, `affiliate_url`, `name`, `price`, `description`, `specs` (JSON), `rating`, `images` (JSON list), `crawled_at`, `created_at`

**Post**: `id`, `product_id` (FK), `content`, `images` (JSON list), `status`, `scheduled_at`, `fb_post_id`, `threads_post_id`, `published_at`, `review_notes`, `created_at`

Post status flow: `draft → pending_review → approved → scheduled → published` (can also go to `rejected` from `pending_review`)

**Config**: key-value store (`key` PK, `value`, `updated_at`)

JSON columns (`specs`, `images`) use property getters/setters that serialize/deserialize automatically. Relationships are eager-loaded (`lazy="joined"`).

## Config System

- `config/config.yaml` — all app configuration (AI models, content style, scheduler intervals, publishing platforms)
- `config/.env` — secrets (API keys, bot tokens) — loaded by `python-dotenv`
- `src/utils/config.py` — `get_config()` singleton; `Config` dataclass with nested config objects
- Paths in config (e.g. `database.path`) are relative to project root

## AI Provider Pattern

Planned interface in `src/providers/`:
```python
class AIProvider:
    def generate_text(self, prompt: str) -> str
    def generate_image(self, prompt: str) -> Image
    def extract_product_info(self, url: str) -> ProductInfo
```
Adapters: `ClaudeAdapter`, `OpenAIAdapter`, `ReplicateAdapter`. Swapping models = changing config values only, no code changes.

Default assignments: **Claude Haiku** for writing, **GPT-4o-mini** for crawling/extraction, **Replicate SD** for images. All configurable in `config.yaml` under `ai.writer`, `ai.crawler`, `ai.image`.

## Current Implementation State

Only **M0** (project init) is implemented:
- Directory structure, dependencies, SQLAlchemy models, config loader, logger, `main.py` skeleton

Milestones M1–M4 (crawler, generator, bot, publisher) are not yet built. See `docs/04-plan.md` for full task breakdown.

## Key Docs

| File | Content |
|------|---------|
| `docs/01-problem.md` | Problem statement & goals |
| `docs/02-requirements.md` | Functional & non-functional requirements, scope |
| `docs/03-architecture.md` | Architecture, data model, technology choices |
| `docs/04-plan.md` | Milestones, tasks, dependencies, estimates |
| `docs/decisions.md` | Decision log with rationale |

## Skills

Khi làm việc với dự án này, sử dụng skill tương ứng khi có yêu cầu phù hợp:

| Skill | Khi nào dùng |
|-------|-------------|
| `du-an` | Thảo luận ý tưởng mới, phân tích yêu cầu, thiết kế hệ thống (BA + SA) |
| `milestone-runner` | Chạy các task trong milestone từ `docs/04-plan.md` |
| `simplify` | Sau mỗi thay đổi code — review lại để tối ưu, phát hiện trùng lặp, sửa vấn đề |
| `security-review` | Trước khi hoàn thành thay đổi lớn — kiểm tra bảo mật |
| `review` | Khi tạo pull request |
| `claude-api` | Khi chỉnh sửa AI provider adapter hoặc tuning model behavior |
| `update-config` | Khi cần chỉnh settings.json, permissions, hoặc environment variables |

## Important Constraints

- Windows only (no bash scripts, use PowerShell or cross-platform Python)
- SQLite for local dev, PostgreSQL only when moving to cloud (config-driven)
- Vietnamese language content, personal/friendly tone
- Single user (admin), no multi-tenant concerns
- Must avoid Shopee anti-crawl — use rate limiting + Selenium fallback
- Threads API is limited; Phase 1 fallback: copy post text back to Telegram for manual posting
- On startup, check for missed scheduled posts and publish them
