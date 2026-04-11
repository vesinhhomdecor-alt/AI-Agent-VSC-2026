CHIEN AI 2026

## 🚀 BẠN MUỐN LÀM GÌ?

1. **Chạy app** → làm theo Bước 1–4 bên dưới
2. **Đổi AI nói gì** → sửa `prompts/prompts.txt`
3. **Dạy AI kiến thức** → sửa `knowledge/knowledge.txt`
4. **Thêm hướng dẫn chi tiết** → thêm file vào `database/`
5. **Đổi giao diện** → `ui/branding.txt`

👉 **Không cần biết code**, chỉ cần sửa file txt.

## Template để bán đa ngành

**Bộ mẫu có sẵn (copy–sửa, không cần code):** thư mục `templates/` — mỗi ngành 4 file (`agent_config.txt`, `knowledge.txt`, `prompts.txt`, `branding.txt`). Xem `templates/_huong_dan_su_dung.txt`. Bản **high-conversion** (dẫn hỏi → CTA): `templates/high_conversion/` và file flow theo ngành trong `templates/high_conversion/flows/`.

**Trong chat**, tra cứu tài liệu `database/goi_y_template_da_nganh.txt` để nhắc nhanh: template nằm ở `templates/`, không nhồi vào `database/` để tra cứu deploy vẫn sạch.

Khi bán / nhân bản tay (không dùng sẵn trong `templates/`), người mua chỉ cần sửa:

1. **`agent_config.txt`** — đổi vai trò & giới hạn (1 file)
2. **`knowledge/knowledge.txt`** — đổi nội dung ngắn AI luôn nhớ
3. **`prompts/prompts.txt`** — đổi cách nói, lời chào
4. **`ui/branding.txt`** — đổi tên thương hiệu trên giao diện

**DONE** = một AI Agent mới cho ngành đó.

---

# Hướng Dẫn Thực Hành (Version No-Code) - Triển Khai Sản Phẩm Phễu AI Agent

## Tóm tắt nhanh (cấu trúc repo)

| Muốn chỉnh… | Mở file / thư mục |
|-------------|-------------------|
| Cách AI nói, lời chào | `prompts/prompts.txt` |
| Vai trò tóm tắt (1 file) | `agent_config.txt` |
| Kiến thức luôn có trong đầu | `knowledge/knowledge.txt` (và các `.txt` trong `knowledge/`) |
| Quy trình triển khai dài (GitHub, Streamlit, API…) — thực hành tra cứu hybrid | `database/*.txt` (ví dụ: `trien_khai_streamlit_cloud_va_secrets.txt`) + `database/danh_sach_tu_khoa_tim_kiem_dong_nghia.txt` — chi tiết: `database/huong_dan.txt` |
| Chữ trên giao diện (không vào AI) | `ui/branding.txt` |
| **Đổi vai trò / tính cách AI** | Chủ yếu: `prompts/prompts.txt` + `knowledge/knowledge.txt`; kèm `ui/branding.txt`, tùy chọn `database/` — chi tiết trong `huong_dan_nhanh.txt` |
| Hướng dẫn Markdown đọc trên GitHub (**không** tự nạp vào AI) | `docs/README.md`, `docs/huong_dan_dung_chatgpt.md`, `docs/setup_streamlit.md`, `docs/get_groq_key.md`, `docs/get_gemini_key.md` |
| Đọc 1 phút | `huong_dan_nhanh.txt` |
| Mẫu ngành (spa, BĐS, …) — copy vào 4 file gốc | `templates/` + `templates/_huong_dan_su_dung.txt` |

Chào mừng bạn đến với khóa học thực hành "Tự tạo AI Agent". Thay vì phải học lập trình khô khan, chúng ta sẽ bắt tay vào việc như một người Quản lý Dự án với công cụ có sẵn. Đây là ứng dụng AI Agent mẫu xây dựng trên Streamlit, sử dụng Groq làm bộ não vận hành chính.

Dưới đây là 4 bước để bạn tự tin mang con AI của riêng mình lên Internet.

> Lưu ý: File `prepare_knowledge.py` và tài liệu trong `Tai_Lieu_Cho_Giang_Vien/` là công cụ dành cho giảng viên để chuẩn bị dữ liệu cho hệ AI Trợ giảng riêng, không phải bước bắt buộc cho học viên khi triển khai sản phẩm phễu này.

---

## BƯỚC 1: Chuẩn bị 2 tài khoản thiết yếu
1. Truy cập [Github.com](https://github.com/) và đăng ký tài khoản lưu trữ miễn phí. Quá trình tạo có thể bắt giải đố hình ảnh (chọn vòng xoay con vật), hãy kiên nhẫn.
2. Truy cập nền tảng [Share.streamlit.io](https://share.streamlit.io/). Tại màn hình đăng nhập, hãy chọn nút **"Continue with Github"**. Bấm nút **Authorize** màu xanh lá dể liên kết 2 tài khoản.

## BƯỚC 2: Tải não bộ cho AI (Mã API Key của Groq)
Để AI trở nên siêu việt, chúng ta cần mượn bộ vi xử lý miễn phí của Groq.
1. Truy cập [console.groq.com](https://console.groq.com/keys) và đăng nhập bằng Google.
2. Bấm nút **Create API Key**. Đặt tên cho key (VD: "KhoaHocAI") và bấm Save.
3. Một chuỗi chữ rất dài bắt đầu bằng `gsk_...` sẽ hiện ra. **COPY NGAY LẬP TỨC** và đừng tắt vội trang web!

## BƯỚC 3: "Clone" (Tải) sản phẩm về máy tính của bạn
1. Tải và cài đặt phần mềm **Github Desktop** trên máy tính. Đăng nhập nó bằng tài khoản Github của bạn.
2. Mở đường link chứa Mã nguồn khóa học này trên Github (do giảng viên cung cấp). Bấm nút màu xanh lá **Code** -> Chọn **Open with Github Desktop**.
3. Phần mềm Github Desktop sẽ tự động kéo toàn bộ code về máy bạn giống y hệt như kéo thư mục Google Drive.
4. Mở thư mục code bạn vừa kéo về. Tìm tệp tin có tên là `.env.example`, đổi tên nó thành đúng cụm chữ `.env` (tức là xóa chữ example ở phần đuôi đi). 
5. Nhấn đúp chuột phải > Open With > Notepad để mở file `.env`. Bạn sẽ thấy dòng `GROQ_API_KEY="your_groq_api_key_here"`. Hãy thay phần chữ bên trong dấu ngoặc kép bằng key `gsk_...` của bạn. Bấm Lưu lại (Ctrl + S).

## BƯỚC 4: Xuất bản AI lên trang web của bạn (QUAN TRỌNG)
1. Mở lại ứng dụng **Github Desktop** vừa nãy. Ở góc dưới bên trái có ô Summary, hãy gõ 1 dòng bất kỳ vào đó (Ví dụ: "Upload API Key xong").
2. Bấm nút màu xanh dương **Commit to main**, sau đó nhìn lên góc trên cùng màn hình bấm **Push origin**. Vậy là mã nguồn chuẩn xác đã an toàn nằm trên kho mạng của bạn.
3. Trở về cái trang [Share.streamlit.io](https://share.streamlit.io/) ở bước đầu, tìm bấm nút màu cam hoặc xanh **New App**.
4. Điền tên repo Github của mã nguồn bạn. Tại ô "**Main file path**", hãy gõ vào đó đúng cụm từ: `app.py`.
5. ⚠️ **CHỜ ĐÃ:** Ở ngay phía dưới khung, ấn vào chữ **Advanced Settings...**. Một khung màu đen hiện ra tên là Secret. Hãy mở file `.env` chứa cái API Key của bạn ra, bôi đen copy DÁN TOÀN BỘ VÀO khung đen này. Đồng thời, cấu hình thêm key Gemini nếu dùng dự phòng. Nhấn Save.
6. Bấm nút **Deploy** màu xanh. Chờ khoảng 1 - 2 phút (màn hình sẽ trượt log hệ thống mờ ảo 1 xíu), và BÙM! Ứng dụng của riêng bạn đã chính thức chạy trên Internet. Trải nghiệm nhắn tin ngay nhé.

---

## 📚 TÙY CHỈNH NÂNG CAO SAU KHI DEPLOY
Chỉ cần thực hiện sửa code trên máy tính, mọi thứ trên web sẽ tự được nâng cấp.

### 0. Cách đơn giản nhất để “cá nhân hoá” (khuyến nghị khi bạn bán lại repo)
- Repo này có 2 file tổng để tuỳ chỉnh nhanh theo từng ngành:
  - `prompts/prompts.txt`: quy định cách AI nói (vai trò, luật trả lời, lời chào, fallback, 2 dòng tiêu đề giao diện...)
  - `knowledge/knowledge.txt`: toàn bộ kiến thức để AI bám vào trả lời (dịch vụ, quy trình, giá, chính sách, FAQ...)
- Cách làm nhanh bằng ChatGPT (chọn 1 trong 2 cách xuất kết quả):
  1. Mở ChatGPT và **upload từng file** ở trên.
  2. Dán “thông tin/kiến thức” của ngành bạn (dịch vụ, quy trình, giá, chính sách, câu hỏi thường gặp...).
  3. Bảo ChatGPT:
     - **Cách A (copy/paste)**: “Hãy xuất ra TOÀN BỘ nội dung file mới để tôi copy dán thay thế”.
     - **Cách B (tải file)**: “Hãy tạo file mới để tôi tải về” (nếu ChatGPT hỗ trợ file), nếu không thì dùng Cách A.
- Sau khi cập nhật xong, quay lại Github Desktop -> **Commit & Push** để Streamlit tự cập nhật.

### 1. Dạy thêm Kiến thức (Knowledge) cho AI
- Di chuyển vào thư mục `knowledge/`.
- Tạo các file `.txt` mới tinh theo từng chủ đề tài liệu của công ty/dự án của bạn (VD: `bao_gia.txt`).
- Mở đúp file `.txt` mới, soạn thảo/dán quy trình ngắn gọn, rõ bước vào đó.
- Quay lại Github Desktop, làm hệt Bước 4.2 *(bấm Commit to main và Push origin)*. Streamlit sẽ tiếp thu dữ liệu mới trong 1 phút.

### 2. Thay đổi Tính cách AI (Prompt)
- Mở thư mục `prompts/`.
- Cách khuyến nghị: mở file `prompts.txt` và chỉnh các khối `### system_prompt.txt`, `### greeting.txt`, `### fallback_prompt.txt`...
- Quay lại Github Desktop -> Commit & Push là xong.

---
> 🏆 **Sản phẩm bản quyền thuộc về [ledacchien.com](https://ledacchien.com) - ĐT: 0918659493**
