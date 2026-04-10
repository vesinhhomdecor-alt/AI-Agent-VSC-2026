# ---------------------------------------------------------
# App configuration
# ---------------------------------------------------------
import os
from dotenv import load_dotenv
try:
    import streamlit as st
except Exception:
    st = None

# Tải biến môi trường từ file .env nếu chạy local
load_dotenv()

def get_config(key, default=None):
    """
    Lấy config từ Streamlit secrets (nếu đã deploy) 
    hoặc environment variable (nếu chạy local).
    """
    if st is not None:
        try:
            if key in st.secrets:
                return st.secrets[key]
        except Exception:
            pass
    return os.getenv(key, default)

def get_config_list(key, default=None):
    """
    Nhận cấu hình dạng list từ Streamlit secrets hoặc ENV.
    - Secrets có thể là list YAML hoặc string.
    - ENV thường là chuỗi phân tách bởi dấu phẩy.
    """
    val = get_config(key, default)
    if val is None:
        return []
    if isinstance(val, (list, tuple)):
        return [str(x).strip() for x in val if str(x).strip()]
    if isinstance(val, str):
        return [x.strip() for x in val.split(",") if x.strip()]
    return [str(val).strip()] if str(val).strip() else []

GROQ_API_KEY = get_config("GROQ_API_KEY")
GEMINI_API_KEY = get_config("GEMINI_API_KEY")
OPENAI_API_KEY = get_config("OPENAI_API_KEY")

# Thứ tự ưu tiên gọi LLM (từ trên xuống). API nào lỗi/quá quota sẽ tự chuyển xuống API tiếp theo.
# Ví dụ: "groq,gemini" hoặc "groq,openai,gemini"
LLM_PROVIDERS = [p.lower() for p in get_config_list("LLM_PROVIDERS", "groq,gemini")]

MODEL_PRIMARY = get_config("MODEL_PRIMARY", "llama3-8b-8192") # default model name
MODEL_FALLBACK = get_config("MODEL_FALLBACK", "gemini-1.5-flash") # default model name
OPENAI_MODEL = get_config("OPENAI_MODEL", "gpt-4o-mini")

# Timeout/output là trade-off giữa tốc độ và độ ổn định.
# Mặc định để "dễ chạy" (ít lỗi deadline) hơn là ép nhanh.
LLM_TIMEOUT_SECONDS = int(get_config("LLM_TIMEOUT_SECONDS", "60"))
LLM_MAX_OUTPUT_TOKENS = int(get_config("LLM_MAX_OUTPUT_TOKENS", "1024"))
