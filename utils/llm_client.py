# ---------------------------------------------------------
# Internal module
# ---------------------------------------------------------
import time

from groq import Groq
import google.generativeai as genai
from utils.config import (
    GROQ_API_KEY,
    GEMINI_API_KEY,
    OPENAI_API_KEY,
    LLM_PROVIDERS,
    MODEL_PRIMARY,
    MODEL_FALLBACK,
    OPENAI_MODEL,
    LLM_TIMEOUT_SECONDS,
    LLM_MAX_OUTPUT_TOKENS,
    LLM_PROVIDER_COOLDOWN_SECONDS,
)


def _cooldown_key(p: str) -> str:
    if p in ("openai", "gpt", "chatgpt"):
        return "openai"
    return p


def provider_cooldown_key(p: str) -> str:
    """Dùng chung với session cooldown dict (groq / openai / gemini)."""
    return _cooldown_key(str(p).strip().lower())


def _is_quota_or_rate_error(e: Exception) -> bool:
    """Lỗi có thể hết sau vài phút — dùng cooldown thay vì gọi lại liên tục."""
    t = str(e).lower()
    if "api_key_invalid" in t or "invalid api key" in t or "incorrect api key" in t:
        return False
    markers = (
        "429",
        "quota",
        "rate limit",
        "rate_limit",
        "too many requests",
        "resource_exhausted",
        "overloaded",
        "deadline expired",
        "503",
    )
    return any(m in t for m in markers)


def _api_chat_history(history: list) -> list[dict]:
    """Groq/OpenAI chỉ nhận role + content; bỏ metadata app (vd: provider)."""
    out = []
    for m in history or []:
        if not isinstance(m, dict):
            continue
        role = m.get("role")
        content = m.get("content")
        if role not in ("user", "assistant", "system") or content is None:
            continue
        out.append({"role": role, "content": str(content)})
    return out


class LLMClient:
    def __init__(self):
        if GROQ_API_KEY:
            try:
                self.groq_client = Groq(api_key=GROQ_API_KEY, timeout=LLM_TIMEOUT_SECONDS)
            except TypeError:
                self.groq_client = Groq(api_key=GROQ_API_KEY)
        else:
            self.groq_client = None
        
        if GEMINI_API_KEY and MODEL_FALLBACK:
            genai.configure(api_key=GEMINI_API_KEY)
            self.gemini_model = genai.GenerativeModel(MODEL_FALLBACK)
        else:
            self.gemini_model = None

        # OpenAI client được import/lazy-init để app vẫn chạy nếu không dùng GPT.
        self._openai_client = None

    def ask_groq(self, messages):
        if not self.groq_client:
            raise Exception("Chưa cấu hình GROQ_API_KEY")
        if not MODEL_PRIMARY:
            raise Exception(
                "Chưa cấu hình MODEL_PRIMARY trong Secrets/.env (tên model Groq, xem docs Groq)."
            )

        try:
            chat_completion = self.groq_client.chat.completions.create(
                messages=messages,
                model=MODEL_PRIMARY,
                temperature=0.3,
                max_tokens=LLM_MAX_OUTPUT_TOKENS,
            )
            return chat_completion.choices[0].message.content
        except Exception as e:
            raise Exception(f"Groq API Error: {str(e)}")

    def ask_gemini(self, system_prompt, history, question):
        if not GEMINI_API_KEY:
            raise Exception("Chưa cấu hình GEMINI_API_KEY")
        if not MODEL_FALLBACK:
            raise Exception(
                "Chưa cấu hình MODEL_FALLBACK hoặc GEMINI_MODEL trong Secrets/.env (tên model Gemini)."
            )
        if not self.gemini_model:
            raise Exception("Không khởi tạo được Gemini (kiểm tra GEMINI_API_KEY và tên model).")
            
        try:
            # Gemini xử lý lịch sử hơi khác Groq, tạo một chuỗi văn bản dài để dự phòng
            prompt_text = f"System: {system_prompt}\n\n"
            for msg in _api_chat_history(history):
                role = "User" if msg["role"] == "user" else "Assistant"
                prompt_text += f"{role}: {msg['content']}\n"
            
            prompt_text += f"User: {question}\nAssistant: "
            
            response = self.gemini_model.generate_content(
                prompt_text,
                generation_config={"max_output_tokens": LLM_MAX_OUTPUT_TOKENS},
                request_options={"timeout": LLM_TIMEOUT_SECONDS},
            )
            return response.text
        except Exception as e:
            raise Exception(f"Gemini API Error: {str(e)}")

    def _get_openai_client(self):
        if self._openai_client is not None:
            return self._openai_client
        if not OPENAI_API_KEY:
            raise Exception("Chưa cấu hình OPENAI_API_KEY")
        try:
            from openai import OpenAI
        except Exception as e:
            raise Exception(f"Thiếu thư viện openai (pip install openai). Chi tiết: {e}")
        self._openai_client = OpenAI(api_key=OPENAI_API_KEY)
        return self._openai_client

    def ask_openai(self, system_prompt, history, question):
        if not OPENAI_MODEL:
            raise Exception(
                "Chưa cấu hình OPENAI_MODEL trong Secrets/.env (tên model OpenAI)."
            )
        client = self._get_openai_client()
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(_api_chat_history(history))
        messages.append({"role": "user", "content": question})
        try:
            resp = client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=messages,
                temperature=0.3,
                max_tokens=LLM_MAX_OUTPUT_TOKENS,
                timeout=LLM_TIMEOUT_SECONDS,
            )
            return resp.choices[0].message.content
        except Exception as e:
            raise Exception(f"OpenAI API Error: {str(e)}")

    def ask(self, system_prompt, history, question):
        """Giữ tương thích: chỉ trả về text."""
        return self.ask_with_meta(system_prompt, history, question)["text"]

    def ask_with_meta(
        self,
        system_prompt,
        history,
        question,
        provider_cooldown_until: dict | None = None,
        *,
        _ignore_cooldown: bool = False,
        provider_order: list[str] | None = None,
    ) -> dict:
        """
        Gửi yêu cầu theo thứ tự provider (mặc định LLM_PROVIDERS).
        provider_order: xoay vòng ưu tiên (vd bắt đầu từ nút sidebar) — fallback vẫn theo danh sách đó.
        """
        last_err = None
        providers = list(provider_order) if provider_order is not None else list(LLM_PROVIDERS)
        if not providers:
            raise Exception(
                "Chưa cấu hình LLM_PROVIDERS và không có API key nào (GROQ / OPENAI / GEMINI)."
            )
        now = time.time()
        tried_any_call = False

        for p in providers:
            # Bỏ qua provider chưa cấu hình key — chỉ cần 1 API trong LLM_PROVIDERS là app vẫn chạy.
            if p == "groq" and not self.groq_client:
                continue
            if p == "gemini" and not self.gemini_model:
                continue
            if p in ("openai", "gpt", "chatgpt") and not OPENAI_API_KEY:
                continue
            ck = _cooldown_key(p)
            if (
                not _ignore_cooldown
                and provider_cooldown_until is not None
            ):
                until = float(provider_cooldown_until.get(ck, 0) or 0)
                if until > now:
                    continue
            tried_any_call = True
            try:
                if p == "groq":
                    messages = [{"role": "system", "content": system_prompt}]
                    messages.extend(_api_chat_history(history))
                    messages.append({"role": "user", "content": question})
                    out = {"text": self.ask_groq(messages), "provider": "groq", "model": MODEL_PRIMARY}
                elif p == "gemini":
                    out = {
                        "text": self.ask_gemini(system_prompt, history, question),
                        "provider": "gemini",
                        "model": MODEL_FALLBACK,
                    }
                elif p in ("openai", "gpt", "chatgpt"):
                    out = {
                        "text": self.ask_openai(system_prompt, history, question),
                        "provider": "openai",
                        "model": OPENAI_MODEL,
                    }
                else:
                    last_err = Exception(f"Provider không hỗ trợ: {p}")
                    continue
                if provider_cooldown_until is not None:
                    provider_cooldown_until.pop(ck, None)
                return out
            except Exception as e:
                last_err = e
                print(f"Provider {p} failed: {e}")
                if (
                    provider_cooldown_until is not None
                    and _is_quota_or_rate_error(e)
                    and LLM_PROVIDER_COOLDOWN_SECONDS > 0
                ):
                    provider_cooldown_until[ck] = now + LLM_PROVIDER_COOLDOWN_SECONDS
                continue

        # Có provider đã cấu hình nhưng đều đang cooldown → thử 1 vòng bỏ cooldown (tránh kẹt im lặng).
        has_ready = any(
            (p == "groq" and self.groq_client)
            or (p == "gemini" and self.gemini_model)
            or (p in ("openai", "gpt", "chatgpt") and OPENAI_API_KEY)
            for p in providers
        )
        if (
            not tried_any_call
            and not _ignore_cooldown
            and provider_cooldown_until is not None
            and has_ready
        ):
            return self.ask_with_meta(
                system_prompt,
                history,
                question,
                provider_cooldown_until,
                _ignore_cooldown=True,
                provider_order=providers,
            )

        if last_err is not None:
            raise Exception(f"Tất cả API đều lỗi. Lỗi cuối: {last_err}")
        raise Exception(
            "Không có provider nào trong LLM_PROVIDERS được cấu hình key hợp lệ "
            "(GROQ_API_KEY / OPENAI_API_KEY / GEMINI_API_KEY)."
        )
