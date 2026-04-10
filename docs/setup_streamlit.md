# Hướng dẫn Deploy lên Streamlit

Để mọi người có thể dùng được AI Agent của bạn, bạn cần đưa nó lên Cloud. Streamlit Community Cloud cho phép làm điều này miễn phí.

1. Bạn cần đưa source code lên một repository tren Github của mình (Publish).

2. Truy cập [share.streamlit.io](https://share.streamlit.io/) và đăng nhập bằng tài khoản Github của bạn.

3. Nhấp vào **"New app"**.

4. Lựa chọn Repository mới tạo ở bước 1.

5. Nhập tên nhánh chính (ví dụ: `main`) và chọn đường dẫn đến file chạy chính là `app.py`.

6. Đây là bước CỰC KỲ QUAN TRỌNG: Nhấp vào **Advanced settings** và cấu hình **Secrets**.
   Sao chép toàn bộ nội dung của file `.env` (chứa các API Key) và dán vào ô Secrets.

7. Nhấp vào **Deploy** và đợi Streamlit cấp quyền và build ứng dụng của bạn. Xong!

## Gợi ý: soạn / rút gọn bằng ChatGPT

Nếu bạn muốn biến ghi chú cá nhân thành checklist hoặc bản hướng dẫn giống file này, mở **[huong_dan_dung_chatgpt.md](huong_dan_dung_chatgpt.md)** và copy các prompt mẫu (mục 1 và 2).

## Cấu hình nhiều API (tự động fallback)

Ứng dụng hỗ trợ khai báo **nhiều API** và sẽ gọi theo **thứ tự ưu tiên** bạn khai báo.

- Nếu API đứng trước bị **lỗi**, **rate-limit**, hoặc **vượt quota miễn phí**, ứng dụng sẽ tự động chuyển sang API kế tiếp.
- Ứng dụng vẫn chạy bình thường nếu bạn chỉ cấu hình **1 API**.

Trong `Secrets` (hoặc `.env` khi chạy local), bạn có thể khai báo:

- `LLM_PROVIDERS`: danh sách provider theo thứ tự ưu tiên, phân tách bởi dấu phẩy.
  - Ví dụ: `groq,gemini` hoặc `groq,openai,gemini`
- Các API key tương ứng:
  - `GROQ_API_KEY=...`
  - `GEMINI_API_KEY=...`
  - `OPENAI_API_KEY=...` (tuỳ chọn; code mẫu không bắt buộc dùng GPT)
- Model (tuỳ chọn):
  - `MODEL_PRIMARY` (Groq), `MODEL_FALLBACK` (Gemini), `OPENAI_MODEL` (OpenAI)

---
> 🏆 **Sản phẩm bản quyền thuộc về [ledacchien.com](https://ledacchien.com) - ĐT: 0918659493**
