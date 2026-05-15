# Code QA

Review code Python trong affiliate-pipeline sau mỗi milestone. Phát hiện: sai pattern dự án, code trùng lặp, import sai, thiếu nhất quán, bug tiềm ẩn.

## Khi nào dùng

- Người dùng nói "review code", "check code", "QA", "kiểm tra code", "simplify"
- Sau khi hoàn thành 1 milestone hoặc 1 task lớn
- Trước khi commit

## Cách hoạt động

### Bước 1: Xác định phạm vi

- Nếu người dùng chỉ định file/thư mục → review đúng phạm vi đó
- Nếu không → review tất cả file `.py` trong `src/` được thay đổi gần đây (dùng `git diff`)

### Bước 2: Kiểm tra từng hạng mục

#### 2.1 SQLAlchemy Models (`src/models/`)

- [ ] Mọi class kế thừa từ `Base` (`from src.models.base import Base`)
- [ ] JSON columns dùng property getter/setter pattern (như `Product.specs`, `Product.images`, `Post.images`)
- [ ] JSON setter dùng `json.dumps(value, ensure_ascii=False)`
- [ ] Relationship dùng `lazy="joined"` cho eager loading
- [ ] `__repr__` ngắn gọn, không in toàn bộ field
- [ ] Không import circular giữa các model
- [ ] String columns có length rõ ràng (không dùng `String` không length)

#### 2.2 Config System (`src/utils/config.py`)

- [ ] Mọi module đọc config qua `get_config()` singleton — không đọc trực tiếp file
- [ ] Không ai gọi `Config.load()` ngoài `get_config()`
- [ ] Path luôn dùng `PROJECT_ROOT / relative_path` — không hardcode

#### 2.3 Logger

- [ ] Dùng `logging.getLogger("affiliate")` — không tự tạo logger mới
- [ ] Không dùng `print()` cho log — luôn qua logger

#### 2.4 Import

- [ ] Absolute import từ `src.` — không relative import (`..models`, `.utils`)
- [ ] Import theo thứ tự: stdlib → third-party → project modules (cách nhau 1 dòng trắng)
- [ ] Không `import *`

#### 2.5 AI Providers (`src/providers/`)

- [ ] Mọi adapter implement đúng `AIProvider` interface
- [ ] Provider được chọn qua config, không hardcode
- [ ] API key lấy từ env (qua config), không hardcode

#### 2.6 Tổng quát

- [ ] **Code trùng lặp**: logic giống nhau >3 dòng ở 2 nơi → tách hàm chung
- [ ] **Hàm quá dài**: >40 dòng → cân nhắc tách
- [ ] **File quá to**: >300 dòng → cân nhắc tách module
- [ ] **Hardcode**: không số ma thuật, không URL/string cố định — dùng config
- [ ] **Error handling**: có try/except cho external calls (API, network, file I/O)
- [ ] **Rate limiting**: chỗ nào gọi external API có rate limit/retry
- [ ] **Windows compatibility**: path dùng `pathlib.Path`, không dùng `os.system` với lệnh Unix
- [ ] **SQL injection**: dùng SQLAlchemy ORM (không raw SQL string nối)
- [ ] **Secret leak**: không log API key, token; không commit `.env`
- [ ] **Dead code**: không function/class/variable unused
- [ ] **Typing**: Mapped column dùng đúng type hint

### Bước 3: Sửa vấn đề tìm thấy

Sửa trực tiếp vào file, không tạo file mới trừ khi thực sự cần. Ưu tiên:
1. Bug / sai logic → sửa ngay
2. Sai pattern dự án → sửa ngay
3. Code trùng lặp → refactor nhẹ
4. Thiếu type hint / style → sửa nếu nhanh

### Bước 4: Báo cáo

Ghi ngắn gọn những gì đã sửa và lý do. Nếu có vấn đề không sửa được (cần clarify), hỏi người dùng.

## Quy tắc khi sửa

1. **Không over-refactor** — 3 dòng giống nhau chưa đáng để tách hàm
2. **Không viết thêm docstring** — trừ khi logic thực sự khó hiểu
3. **Giữ diff nhỏ** — chỉ sửa cái cần sửa
4. **Không thay đổi behavior** — refactor không được làm hỏng logic
5. **Chạy test sau khi sửa** — `pytest tests/ -xvs` để xác nhận không regression
