# Dùng ChatGPT để soạn / chỉnh tài liệu (docs, knowledge, database)

Các file trong `docs/` là **Markdown đọc trên GitHub**. ChatGPT **không** tự đưa nội dung vào app; sau khi soạn xong, bạn **copy** vào đúng file trong repo (hoặc vào `knowledge/`, `database/` nếu muốn AI trong app bám theo).

---

## 1) Tạo bản checklist deploy từ ghi chú lộn xộn

Dán prompt sau vào ChatGPT, thay phần trong `<>`:

```
Tôi đang deploy app Streamlit + Python, entry là app.py, API trong Secrets.
Dưới đây là ghi chú thô của tôi:
<dán ghi chú>

Hãy xuất ra:
1) Checklist 7–10 bước ngắn gọn, đánh số, tiếng Việt.
2) Cảnh báo 3 lỗi thường gặp (Secrets, nhánh main, requirements.txt).
Không thêm lời dẫn dài; chỉ xuất nội dung để tôi dán vào file Markdown.
```

---

## 2) Viết lại cho đúng “giọng hướng dẫn học viên No-Code”

```
Hãy viết lại đoạn sau thành hướng dẫn cho người không biết code, tiếng Việt, ngắn gọn, bullet:
<dán đoạn từ setup_streamlit.md hoặc tài liệu của bạn>

Giữ đúng các bước kỹ thuật; không bịa thêm bước mới.
```

---

## 3) Đồng bộ nội dung sang `knowledge/knowledge.txt` (AI luôn đọc)

```
Dưới đây là tài liệu Markdown về deploy Streamlit:
<dán nội dung>

Hãy rút gọn còn khoảng 40–60 dòng, dạng plain text / markdown đơn giản, có tiêu đề IN HOA và bullet.
Mục tiêu: tôi dán vào knowledge/knowledge.txt để AI Agent trả lời theo.
Nếu thiếu thông tin, ghi [CẦN BỔ SUNG] thay vì bịa.
```

---

## 4) Đồng bộ sang một file `.txt` trong `database/` (tra cứu theo từ khóa)

```
Hãy chuyển nội dung sau thành một tài liệu .txt cho học viên:
- Dòng 1: TIÊU ĐỀ IN HOA (mô tả chủ đề file).
- Mục tiêu / Các bước / Lưu ý.
- Cuối cùng đề xuất tên file không dấu, ví dụ: huong_dan_xyz.txt

Nội dung nguồn:
<dán Markdown hoặc ghi chú>
```

Sau đó lưu file vào thư mục `database/` và (tuỳ chọn) thêm dòng đồng nghĩa trong `database/danh_sach_tu_khoa_tim_kiem_dong_nghia.txt`.

---

## 5) Sinh thêm từ khóa đồng nghĩa cho file `danh_sach_tu_khoa_tim_kiem_dong_nghia.txt`

```
Tôi có các file trong database/:
<liệt kê tên file .txt>

Hãy tạo các dòng định dạng: tu_khoa_chinh: tu1, tu2, tu3
- Viết không dấu, ngắn, đúng ngữ cảnh kỹ thuật.
- Mỗi chủ đề một dòng; không giải thích thêm.
```

---

## Lưu ý

- **Không** dán API key thật vào ChatGPT nếu bạn không tin tưởng kênh lưu trữ hội thoại.
- Nội dung ChatGPT cần **đọc lại** trước khi commit; có thể sai với phiên bản Streamlit/Groq mới nhất — đối chiếu với [ledacchien.com](https://ledacchien.com) khi cần.

---
> **Bản quyền [ledacchien.com](https://ledacchien.com)** - ĐT: 0918659493
