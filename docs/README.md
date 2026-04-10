# Thư mục `docs/` — hướng dẫn cho người (không tự nạp vào AI)

Các file **Markdown** ở đây dùng để **đọc trên GitHub** hoặc trong IDE. **Ứng dụng Streamlit không tự đọc** `docs/*.md` đưa vào cuộc trò chuyện với LLM.

**An toàn khi thiếu file:** Xóa hoặc không có cả thư mục `docs/` thì app vẫn chạy. Trong giao diện app, mục *Tài liệu* chỉ liệt kê các file **thực sự tồn tại**; file không có sẽ không hiện trong danh sách.

| File | Nội dung |
|------|----------|
| [huong_dan_dung_chatgpt.md](huong_dan_dung_chatgpt.md) | **Prompt mẫu** dùng ChatGPT soạn/chỉnh tài liệu, đồng bộ sang `knowledge/` hoặc `database/` |
| [setup_streamlit.md](setup_streamlit.md) | Deploy lên Streamlit Cloud, Secrets, gợi ý nhiều API |
| [get_groq_key.md](get_groq_key.md) | Lấy Groq API Key |
| [get_gemini_key.md](get_gemini_key.md) | Lấy Gemini API Key |

**Liên hệ với phần AI trong app**

- Muốn AI **trả lời theo** nội dung tương tự: hãy tóm tắt/rút gọn rồi đưa vào `knowledge/knowledge.txt` hoặc tạo file `.txt` trong `database/` (tra cứu theo từ khóa).
- `docs/` giữ vai trò **tài liệu song song** (định dạng đẹp, đọc ngoài app); trùng lặp một phần với các file dài trong `database/` là có chủ đích (một bên cho đọc repo, một bên cho thực hành hybrid trong chat).

Xem thêm: `huong_dan_nhanh.txt` ở gốc repo (mục “Đổi vai trò AI Agent”).
