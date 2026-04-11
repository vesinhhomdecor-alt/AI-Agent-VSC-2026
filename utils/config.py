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

# Thứ tự provider: chỉ từ Secrets/ENV (không hardcode tên model trong code).
# Nếu không khai báo LLM_PROVIDERS: tự suy từ API key đã có (groq -> openai -> gemini).
_raw_providers = [p.lower() for p in get_config_list("LLM_PROVIDERS")]
if _raw_providers:
    LLM_PROVIDERS = _raw_providers
else:
    LLM_PROVIDERS = []
    if GROQ_API_KEY:
        LLM_PROVIDERS.append("groq")
    if OPENAI_API_KEY:
        LLM_PROVIDERS.append("openai")
    if GEMINI_API_KEY:
        LLM_PROVIDERS.append("gemini")

# Tên model do bạn khai báo — không có giá trị mặc định trong Python.
def _strip_model(val):
    if val is None:
        return None
    s = str(val).strip()
    return s if s else None


MODEL_PRIMARY = _strip_model(get_config("MODEL_PRIMARY"))
MODEL_FALLBACK = _strip_model(get_config("MODEL_FALLBACK")) or _strip_model(get_config("GEMINI_MODEL"))
OPENAI_MODEL = _strip_model(get_config("OPENAI_MODEL"))

# Timeout/output là trade-off giữa tốc độ và độ ổn định.
# Mặc định để "dễ chạy" (ít lỗi deadline) hơn là ép nhanh.
LLM_TIMEOUT_SECONDS = int(get_config("LLM_TIMEOUT_SECONDS", "60"))
LLM_MAX_OUTPUT_TOKENS = int(get_config("LLM_MAX_OUTPUT_TOKENS", "1024"))
# Sau lỗi quota/rate-limit: tạm không gọi provider đó (giây); hết hạn sẽ thử lại từ đầu danh sách như bình thường.
LLM_PROVIDER_COOLDOWN_SECONDS = int(get_config("LLM_PROVIDER_COOLDOWN_SECONDS", "60"))
