# ---------------------------------------------------------
# UI loader (không nạp vào system prompt)
# ---------------------------------------------------------
from pathlib import Path


def get_ui_branding_lines():
    """
    Đọc 2 dòng (title, message) từ ui/branding.txt để hiển thị trên giao diện.
    File này KHÔNG thuộc prompts/knowledge, tránh bị AI học theo và lặp lại.
    """
    path = Path("ui") / "branding.txt"
    if not path.exists():
        return "", ""

    try:
        with open(path, "r", encoding="utf-8") as f:
            raw = f.read()
    except Exception:
        return "", ""

    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    if not lines:
        return "", ""
    if len(lines) == 1:
        return lines[0], ""
    return lines[0], lines[1]
