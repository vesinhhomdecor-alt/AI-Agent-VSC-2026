import time

import streamlit as st
from utils.config import LLM_PROVIDERS, OPENAI_API_KEY
from utils.llm_client import LLMClient, provider_cooldown_key
from utils.knowledge_loader import load_all_knowledge
from utils.knowledge_sql import (
    MAX_DOC_CANDIDATES,
    build_knowledge_index,
    load_doc_content,
    suggest_docs_fallback_titles,
)
from utils.prompt_loader import get_system_prompt, get_greeting, get_fallback_prompt
from utils.ui_loader import get_ui_branding_lines
from utils.obf_text import reveal
from pathlib import Path
import re

# -- Cấu hình trang Streamlit --
st.set_page_config(page_title="AI Agent", page_icon="🤖", layout="wide")

# -- Tùy chọn Logo --
import os

# Cấu hình đường dẫn tuyệt đối để tránh lỗi khi chạy từ thư mục khác
current_dir = os.path.dirname(os.path.abspath(__file__))
app_dir = Path(current_dir)
logo_png = os.path.join(current_dir, "image", "logo.png")
logo_jpg = os.path.join(current_dir, "image", "logo.jpg")

logo_path = None
if os.path.exists(logo_png):
    logo_path = logo_png
elif os.path.exists(logo_jpg):
    logo_path = logo_jpg

if logo_path:
    # Hiện ở thanh bên cạch (Sidebar)
    st.sidebar.image(logo_path, use_container_width=True)
    # Hỗ trợ hiển thị logo đẹp ở góc trái trên cùng (chỉ có từ Streamlit >= 1.35)
    if hasattr(st, "logo"):
        st.logo(logo_path)

# -- Footer sidebar (obfuscated) --
_SIDEBAR_FOOTER = reveal(
    [
        "ONjr000XUQm70ZA8UGJ+ASA9DlclUE30gRh6D/roHkQX5fC70LpxBEvWmsx6BV45",
        "GcKMpgx6CPrlHkQXTwYyioLWXANZwNrbBRklkZmUTwZ6OE0jFUJaTQguS0CS2lYX",
        "QoDgzExxN0pDSRQ4S1uwyo5DAQIyioPuUOemwNrDS1qSxE1QAQoyClB9UE30iw96",
        "AFEkCcKNng96BV45kZi8AQoyqI0/FwNUVA89S1qwyoZHARUyqI0/FwNDSA96BVGw",
        "yoJOAQK70Zo8UFX0gUEoAvr7HkQXVafqS1o5HwN2aEEbDFw/BA09bSQeKnoSOGpy",
        "b08ZJHRxXQPzsTVgSwloQRsBFFhuUgo=",
    ]
)
st.sidebar.markdown("---")
_SIDEBAR_FOOTER = _SIDEBAR_FOOTER.strip()
_lines = [ln.strip() for ln in _SIDEBAR_FOOTER.splitlines() if ln.strip()]
_notice = _lines[0] if _lines else _SIDEBAR_FOOTER

_brand_link = (
    "<a href='https://ledacchien.com' target='_blank' style='text-decoration:none'>"
    "<span style='color:#1e88e5;font-weight:700'>LE</span>"
    "<span style='color:#e53935;font-weight:700'>DACCHIEN</span>"
    "<span style='color:#1e88e5;font-weight:700'>.COM</span>"
    "</a>"
)
_contact_html = (
    f"{_brand_link} "
    "<span style='color:#e53935;font-weight:700'>- ĐT:</span> "
    "<span style='color:#1e88e5;font-weight:700'>0918659493</span>"
)

st.sidebar.markdown(f"{_notice}<br/>{_contact_html}", unsafe_allow_html=True)

with st.sidebar.expander("Hướng dẫn nhanh", expanded=False):
    st.markdown(
        """
**Vai trò & giọng nói của AI:** chỉnh trong `prompts/prompts.txt` — **không** ghi cứng trong code Python.

**Vai trò tóm tắt (1 file):** `agent_config.txt` (thư mục gốc, cùng cấp `app.py`).

**Kiến thức nạp mỗi lần chat:** `knowledge/knowledge.txt`

**Mẫu đa ngành / high-conversion (chỉ copy file):** `templates/` — hướng dẫn: `templates/_huong_dan_su_dung.txt`; trong chat có thể tra cứu `database/goi_y_template_da_nganh.txt`.

**Tài liệu tra cứu (tùy chọn):** `database/*.txt` + `database/danh_sach_tu_khoa_tim_kiem_dong_nghia.txt` — trong chat dùng rõ ý *tra cứu tài liệu*, *xem/mở/đọc file*; tối đa **3** gợi ý, chọn **1** file để đọc sâu.

**Giao diện trang:** `ui/branding.txt`

**Sau khi sửa file:** Commit → Push (ví dụ GitHub Desktop).

📄 Bản tóm tắt cấu trúc: `huong_dan_nhanh.txt` · Mục *Tài liệu* chỉ liệt kê **file thực sự có** trong repo.
        """.strip()
    )

def _read_text_file(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8").strip()
    except Exception:
        return ""


def load_agent_config() -> str:
    path = app_dir / "agent_config.txt"
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    return ""


def _list_viewable_docs(root: Path) -> dict[str, Path]:
    skip_dirs = {
        ".git",
        ".venv",
        ".idea",
        ".vscode",
        "__pycache__",
        ".pytest_cache",
        "node_modules",
    }
    docs: list[tuple[str, Path]] = []
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix.lower() not in {".md", ".txt"}:
            continue
        rel = p.relative_to(root)
        if any(part in skip_dirs for part in rel.parts):
            continue
        rel_str = rel.as_posix()
        docs.append((rel_str, p))

    # Thứ tự khoa học: theo đường dẫn tương đối (thư mục -> tên file).
    docs.sort(key=lambda x: x[0].lower())
    return {label: path for label, path in docs}


doc_paths = _list_viewable_docs(app_dir)
if not doc_paths:
    fallback = app_dir / "README.md"
    doc_paths = {"README.md": fallback} if fallback.is_file() else {}

with st.expander("Tài liệu (chỉ xem & copy)", expanded=False):
    st.caption("Hiển thị toàn bộ file `.md` và `.txt` có thật trong repo (đã lọc thư mục hệ thống).")
    if not doc_paths:
        st.info("Không tìm thấy file `.md` hoặc `.txt` nào để xem.")
    else:
        doc_choice = st.selectbox(
            "Chọn tài liệu để xem",
            list(doc_paths.keys()),
            index=0,
        )
        selected_path = doc_paths[doc_choice]
        selected_content = _read_text_file(selected_path)

        if not selected_content:
            st.info(f"Không đọc được nội dung từ `{doc_choice}`.")
        else:
            lang = "markdown" if selected_path.suffix.lower() == ".md" else "text"
            st.code(selected_content, language=lang)

brand_title, brand_message = get_ui_branding_lines()
if brand_title:
    st.markdown(f"<div style='text-align:center; font-size: 2rem; font-weight: 700; line-height: 1.2'>{brand_title}</div>", unsafe_allow_html=True)
if brand_message:
    st.markdown(f"<div style='text-align:center; opacity: 0.85; margin-top: 0.25rem'>{brand_message}</div>", unsafe_allow_html=True)

# -- Tải nội dung cấu hình --
agent_config = load_agent_config()
system_prompt_base = get_system_prompt()
if agent_config:
    system_prompt_base = agent_config + "\n\n" + system_prompt_base
knowledge_text = load_all_knowledge()
greeting = get_greeting()
@st.cache_resource
def _ensure_knowledge_index() -> bool:
    try:
        build_knowledge_index()
        return True
    except Exception:
        return False

_ensure_knowledge_index()


def _compact_knowledge(text: str, max_chars: int = 1800) -> str:
    text = (text or "").strip()
    if not text:
        return ""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    compact = "\n".join(lines)
    if len(compact) <= max_chars:
        return compact
    return compact[:max_chars].rsplit("\n", 1)[0].strip()


knowledge_compact = _compact_knowledge(knowledge_text)

# Gộp System Prompt và Knowledge (thiếu file knowledge vẫn chat được theo kiến thức chung)
if knowledge_compact:
    full_system_prompt = f"{system_prompt_base}\n\n[KIẾN THỨC BỔ SUNG]\n{knowledge_compact}"
else:
    full_system_prompt = (
        f"{system_prompt_base}\n\n"
        "[KIẾN THỨC BỔ SUNG]\n"
        "(Chưa có file kiến thức trong thư mục knowledge. Bạn có thể trả lời theo kiến thức chung.)"
    )


def _is_document_lookup_question(text: str) -> bool:
    t = text.lower().strip()

    # Chỉ trigger khi có ý định RÕ RÀNG tra cứu
    strong_keywords = [
        "tài liệu",
        "tra cứu",
        "xem file",
        "mở file",
        "đọc file",
    ]

    return any(k in t for k in strong_keywords)


def _extract_selected_doc(user_text: str, candidates: list[dict]) -> dict | None:
    text = user_text.strip().lower()

    if len(candidates) == 1:
        return candidates[0]

    num_match = re.search(r"\b([1-9][0-9]?)\b", text)
    if num_match:
        idx = int(num_match.group(1)) - 1
        if 0 <= idx < len(candidates):
            return candidates[idx]

    for doc in candidates:
        file_name = doc.get("file_name", "").lower()
        title = doc.get("title", "").lower()
        if file_name and file_name in text:
            return doc
        if title and title in text:
            return doc
    return None


def _quick_reply(user_text: str) -> str | None:
    t = (user_text or "").strip().lower()
    if not t:
        return None

    greeting_phrases = {
        "hi",
        "hello",
        "chào",
        "xin chào",
        "alo",
        "hey",
        "chào bạn",
        "chao ban",
    }
    greeting_tokens = {"hi", "hello", "chào", "chao", "alo", "hey"}
    thanks = {"cảm ơn", "cam on", "thanks", "thank you", "ok", "oke", "okela"}
    words = [w for w in re.split(r"\s+", t) if w]

    # Câu chào rất ngắn: trả lời tức thì để tránh call LLM chậm/timeout.
    if t in greeting_phrases or (len(words) <= 4 and any(w in greeting_tokens for w in words)):
        return (
            "Chào bạn. Mình hỗ trợ nhanh 3 việc:\n"
            "- Triển khai app Streamlit từng bước\n"
            "- Chỉnh `prompts/knowledge/database`\n"
            "- Tra cứu tài liệu khi bạn ghi rõ: `tra cứu tài liệu ...`"
        )
    identity_patterns = [
        "bạn là ai",
        "ban la ai",
        "ai tạo ra bạn",
        "ai tao ra ban",
        "bạn từ đâu",
        "ban tu dau",
        "của ai",
        "cua ai",
    ]
    if any(p in t for p in identity_patterns):
        return (
            "Tôi là trợ lý AI trên bộ mẫu do ledacchien.com (Lê Đắc Chiến) hướng dẫn triển khai.\n"
            "Tôi hỗ trợ bạn tạo và tùy chỉnh AI Agent Streamlit theo từng bước.\n"
            "Cần hỗ trợ sâu: ledacchien.com · ĐT 0918659493."
        )
    if t in thanks:
        return "Rất vui được hỗ trợ. Bạn cần mình làm tiếp bước nào?"
    return None


# -- Khởi tạo Client LLM --
@st.cache_resource
def get_llm():
    return LLMClient()

llm_client = get_llm()


def _provider_slot_ready(p: str, llm: LLMClient) -> bool:
    p = str(p).strip().lower()
    if p == "groq":
        return llm.groq_client is not None
    if p == "gemini":
        return llm.gemini_model is not None
    if p in ("openai", "gpt", "chatgpt"):
        return bool(OPENAI_API_KEY)
    return False


def _provider_slot_enabled(p: str, llm: LLMClient, cooldown: dict) -> bool:
    if not _provider_slot_ready(p, llm):
        return False
    ck = provider_cooldown_key(p)
    return float(cooldown.get(ck, 0) or 0) <= time.time()


def _sidebar_provider_slot_count() -> int:
    return min(3, len(LLM_PROVIDERS))


def _sync_preferred_provider_index(llm: LLMClient) -> None:
    provs = LLM_PROVIDERS
    if not provs:
        return
    cd = st.session_state.llm_provider_cooldown_until
    n = _sidebar_provider_slot_count()
    idx = int(st.session_state.setdefault("llm_preferred_start_index", 0))
    idx = max(0, min(idx, n - 1))
    if _provider_slot_enabled(provs[idx], llm, cd):
        st.session_state.llm_preferred_start_index = idx
        return
    for j in range(n):
        if _provider_slot_enabled(provs[j], llm, cd):
            st.session_state.llm_preferred_start_index = j
            return
    st.session_state.llm_preferred_start_index = idx


def _rotated_llm_provider_order() -> list[str]:
    full = list(LLM_PROVIDERS)
    if not full:
        return []
    _sync_preferred_provider_index(llm_client)
    idx = int(st.session_state.llm_preferred_start_index)
    n = _sidebar_provider_slot_count()
    idx = max(0, min(idx, n - 1))
    return full[idx:] + full[:idx]


# -- Quản lý State Lịch sử Trò chuyện --
if "messages" not in st.session_state:
    st.session_state.messages = []
    # Thêm câu chào mừng vào lịch sử dưới dạng tin nhắn của trợ lý
    if greeting:
        st.session_state.messages.append({"role": "assistant", "content": greeting, "provider": "app"})
if "pending_docs" not in st.session_state:
    st.session_state.pending_docs = []
if "llm_provider_cooldown_until" not in st.session_state:
    # groq / openai / gemini -> unix time hết cooldown (quota tạm hồi)
    st.session_state.llm_provider_cooldown_until = {}
if "llm_preferred_start_index" not in st.session_state:
    st.session_state.llm_preferred_start_index = 0

_sync_preferred_provider_index(llm_client)

# -- Sidebar: ưu tiên API (tối đa 3 bước đầu của LLM_PROVIDERS) --
st.sidebar.markdown("---")
st.sidebar.caption("Ưu tiên API — thứ tự fallback vẫn xoay vòng đầy đủ trong Secrets.")
_slots = _sidebar_provider_slot_count()
if _slots > 0:
    _cols = st.sidebar.columns(_slots)
    _cd = st.session_state.llm_provider_cooldown_until
    for _i in range(_slots):
        _p = LLM_PROVIDERS[_i]
        _en = _provider_slot_enabled(_p, llm_client, _cd)
        _lbl = f"{_i + 1}. {_p}"
        with _cols[_i]:
            if st.button(
                _lbl,
                key=f"llm_pick_{_i}",
                disabled=not _en,
                type="primary" if st.session_state.llm_preferred_start_index == _i else "secondary",
                use_container_width=True,
            ):
                st.session_state.llm_preferred_start_index = _i
                st.rerun()
else:
    st.sidebar.caption("(Chưa có LLM_PROVIDERS / API key.)")

# -- Hiển thị Lịch sử Trò chuyện --
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("role") == "assistant":
            p = str(msg.get("provider") or "app").lower()
            if p == "groq":
                badge = "<span style='padding:2px 8px;border-radius:999px;background:#E3F2FD;color:#1565C0;font-weight:700;font-size:12px'>Groq</span>"
            elif p in ("openai", "gpt", "chatgpt"):
                badge = "<span style='padding:2px 8px;border-radius:999px;background:#E8F5E9;color:#2E7D32;font-weight:700;font-size:12px'>GPT</span>"
            elif p == "gemini":
                badge = "<span style='padding:2px 8px;border-radius:999px;background:#F3E5F5;color:#6A1B9A;font-weight:700;font-size:12px'>Gemi</span>"
            elif p == "app":
                badge = "<span style='padding:2px 8px;border-radius:999px;background:#ECEFF1;color:#37474F;font-weight:700;font-size:12px'>App</span>"
            else:
                badge = ""
            if badge:
                st.markdown(badge, unsafe_allow_html=True)

# -- Khung Nhập Liệu --
if prompt := st.chat_input("Hỏi tôi bất cứ điều gì..."):
    # Thêm câu hỏi của người dùng vào lịch sử và hiển thị
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Gọi AI để lấy phản hồi
    with st.chat_message("assistant"):
        with st.spinner("Đang suy nghĩ..."):
            try:
                quick = _quick_reply(prompt)
                if quick is not None and not st.session_state.pending_docs:
                    st.markdown(quick)
                    st.session_state.messages.append({"role": "assistant", "content": quick, "provider": "app"})
                # Nếu đang có danh sách tài liệu chờ chọn, ưu tiên xử lý lựa chọn của người dùng.
                elif st.session_state.pending_docs:
                    selected = _extract_selected_doc(prompt, st.session_state.pending_docs)
                    if not selected:
                        options = []
                        for i, d in enumerate(st.session_state.pending_docs, start=1):
                            options.append(f"{i}. `{d['file_name']}` - {d['title']}")
                        response = (
                            "Tôi đang chờ bạn chọn tài liệu để tiết kiệm token.\n\n"
                            "Bạn hãy trả lời theo số thứ tự hoặc tên file:\n"
                            + "\n".join(options)
                            + "\n\nSau đó ghi thêm: bạn muốn tôi tập trung vào phần nào của văn bản đó."
                        )
                        st.markdown(response)
                        st.session_state.messages.append({"role": "assistant", "content": response, "provider": "app"})
                    else:
                        selected_content = load_doc_content(selected["file_name"])
                        if not selected_content.strip():
                            selected_content = (
                                "(Nội dung file trống hoặc không đọc được. Hãy trả lời theo kiến thức chung nếu cần.)"
                            )
                        focused_prompt = (
                            f"{system_prompt_base}\n\n"
                            "[TÀI LIỆU ĐANG ĐƯỢC CHỌN]\n"
                            f"Tên file: {selected['file_name']}\n"
                            f"Tiêu đề: {selected['title']}\n\n"
                            f"{selected_content}"
                        )
                        history = st.session_state.messages[-4:-1]
                        meta = llm_client.ask_with_meta(
                            system_prompt=focused_prompt,
                            history=history,
                            question=prompt,
                            provider_cooldown_until=st.session_state.llm_provider_cooldown_until,
                            provider_order=_rotated_llm_provider_order(),
                        )
                        response = meta["text"]
                        st.session_state.pending_docs = []
                        st.markdown(response)
                        st.session_state.messages.append({"role": "assistant", "content": response, "provider": meta.get("provider")})
                else:
                    # Tra cứu SQL: tối đa 3 ứng viên (chỉ metadata). Nội dung file chỉ đọc 1 file khi bạn chọn.
                    if _is_document_lookup_question(prompt):
                        doc_matches, pick_source = suggest_docs_fallback_titles(prompt)
                        if doc_matches:
                            # Bỏ re-rank bằng AI để tiết kiệm quota — giữ nguyên thứ tự SQL
                            st.session_state.pending_docs = doc_matches
                            lines = []
                            for i, d in enumerate(doc_matches, start=1):
                                lines.append(
                                    f"{i}. `{d['file_name']}` - {d['title']}\n"
                                    f"   - Mô tả: {d['description']}\n"
                                    f"   - Tóm tắt: {d['preview']}"
                                )
                            if pick_source == "strict":
                                head = (
                                    f"Tôi đã tra cứu SQL và chọn tối đa {MAX_DOC_CANDIDATES} văn bản phù hợp "
                                    "(chỉ hiển thị tiêu đề/tóm tắt, chưa nạp toàn bộ nội dung).\n\n"
                                )
                            elif pick_source == "relaxed":
                                head = (
                                    "Không có khớp chính xác; tôi thử tìm lỏng hơn (từ ngắn + từ đồng nghĩa) "
                                    f"và gợi ý tối đa {MAX_DOC_CANDIDATES} tiêu đề gần nhất.\n\n"
                                )
                            else:
                                head = (
                                    "Không khớp từ khóa trong thư viện; đây là "
                                    f"{len(doc_matches)} gợi ý đầu tiên trong danh mục để bạn chọn.\n\n"
                                )
                            response = (
                                head
                                + "\n".join(lines)
                                + "\n\nBạn quan tâm văn bản nào? Trả lời số thứ tự hoặc tên file, "
                                  "và nói rõ bạn muốn hỏi phần gì (chỉ sau đó tôi mới nạp đầy đủ **một** file đã chọn)."
                            )
                            st.markdown(response)
                            st.session_state.messages.append({"role": "assistant", "content": response, "provider": "app"})
                        else:
                            history = st.session_state.messages[-4:-1]
                            meta = llm_client.ask_with_meta(
                                system_prompt=full_system_prompt,
                                history=history,
                                question=prompt,
                                provider_cooldown_until=st.session_state.llm_provider_cooldown_until,
                                provider_order=_rotated_llm_provider_order(),
                            )
                            response = meta["text"]
                            st.markdown(response)
                            st.session_state.messages.append({"role": "assistant", "content": response, "provider": meta.get("provider")})
                    else:
                        # Lấy 3 tin nhắn gần nhất làm ngữ cảnh
                        history = st.session_state.messages[-4:-1]
                        meta = llm_client.ask_with_meta(
                            system_prompt=full_system_prompt,
                            history=history,
                            question=prompt,
                            provider_cooldown_until=st.session_state.llm_provider_cooldown_until,
                            provider_order=_rotated_llm_provider_order(),
                        )
                        response = meta["text"]
                        st.markdown(response)
                        st.session_state.messages.append({"role": "assistant", "content": response, "provider": meta.get("provider")})
            except Exception as e:
                # Nếu tất cả đều lỗi (kể cả fallback), in ra thông báo lỗi nhẹ nhàng
                st.error(f"Xin lỗi, có sự cố kỹ thuật xảy ra. Vui lòng thử lại sau. Chi tiết: {str(e)}")
                fallback_msg = get_fallback_prompt()
                if fallback_msg:
                    st.info(fallback_msg)
