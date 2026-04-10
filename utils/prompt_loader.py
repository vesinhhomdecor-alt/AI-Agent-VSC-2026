# ---------------------------------------------------------
# Internal module
# ---------------------------------------------------------
import os
from pathlib import Path

# Khi thiếu hoặc lỗi file prompts — app vẫn chạy, LLM trả lời theo kiến thức chung.
_DEFAULT_SYSTEM_PROMPT = (
    "Bạn là trợ lý AI thân thiện. Trả lời ngắn gọn, rõ ràng, xưng \"Tôi\" và \"Bạn\". "
    "Nếu không có tài liệu kiến thức cấu hình kèm theo, hãy trả lời theo kiến thức chung của bạn "
    "và có thể nói rõ thông tin không đến từ tài liệu cục bộ."
)
_DEFAULT_GREETING = "Xin chào! Tôi là AI Agent. Bạn cần hỗ trợ gì hôm nay?"
_DEFAULT_FALLBACK = "Hệ thống đang gặp sự cố. Vui lòng thử lại sau."


def _load_text(path: Path) -> str:
    if not path.exists():
        return ""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return ""

def _parse_sections(raw: str) -> dict:
    """
    Parse file tổng hợp dạng:
    ### filename.txt
    <content>
    """
    sections = {}
    current = None
    buf = []
    for line in raw.splitlines():
        if line.startswith("### "):
            if current is not None:
                sections[current] = "\n".join(buf).strip()
            current = line[4:].strip()
            buf = []
        else:
            buf.append(line)
    if current is not None:
        sections[current] = "\n".join(buf).strip()
    return sections

def load_prompt(filename):
    """Đọc prompt theo filename; ưu tiên prompts/prompts.txt để tiết kiệm token."""
    prompts_dir = Path("prompts")

    combined_path = prompts_dir / "prompts.txt"
    if combined_path.exists():
        raw = _load_text(combined_path)
        try:
            sections = _parse_sections(raw)
            if filename in sections:
                return sections[filename].strip()
        except Exception:
            pass

    prompt_path = prompts_dir / filename
    text = _load_text(prompt_path)
    return text.strip() if text else ""

def get_system_prompt():
    text = load_prompt("system_prompt.txt")
    return text if text else _DEFAULT_SYSTEM_PROMPT

def get_greeting():
    text = load_prompt("greeting.txt")
    return text if text else _DEFAULT_GREETING

def get_fallback_prompt():
    text = load_prompt("fallback_prompt.txt")
    return text if text else _DEFAULT_FALLBACK

def get_branding_lines():
    """
    Trả về 2 dòng branding (title, message) từ prompts/ten_thuong_hieu.txt.
    Chỉ lấy đúng 2 dòng đầu; các dòng ghi chú phía dưới sẽ bị bỏ qua.
    """
    raw = load_prompt("ten_thuong_hieu.txt")
    if not raw:
        return "", ""

    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    if len(lines) == 1:
        return lines[0], ""
    return lines[0], lines[1]
