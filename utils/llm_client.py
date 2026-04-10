# ---------------------------------------------------------
# Internal module
# ---------------------------------------------------------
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
)

class LLMClient:
    def __init__(self):
        if GROQ_API_KEY:
            try:
                self.groq_client = Groq(api_key=GROQ_API_KEY, timeout=LLM_TIMEOUT_SECONDS)
            except TypeError:
                self.groq_client = Groq(api_key=GROQ_API_KEY)
        else:
            self.groq_client = None
        
        if GEMINI_API_KEY:
            genai.configure(api_key=GEMINI_API_KEY)
            self.gemini_model = genai.GenerativeModel(MODEL_FALLBACK)
        else:
            self.gemini_model = None

        # OpenAI client được import/lazy-init để app vẫn chạy nếu không dùng GPT.
        self._openai_client = None

    def ask_groq(self, messages):
        if not self.groq_client:
            raise Exception("Chưa cấu hình GROQ_API_KEY")
            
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
        if not self.gemini_model:
            raise Exception("Chưa cấu hình GEMINI_API_KEY")
            
        try:
            # Gemini xử lý lịch sử hơi khác Groq, tạo một chuỗi văn bản dài để dự phòng
            prompt_text = f"System: {system_prompt}\n\n"
            for msg in history:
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
        client = self._get_openai_client()
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(history)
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

    def ask_with_meta(self, system_prompt, history, question) -> dict:
        """
        Gửi yêu cầu theo thứ tự LLM_PROVIDERS.
        API nào lỗi / rate-limit / vượt quota sẽ tự thử API tiếp theo.
        """
        last_err = None
        providers = LLM_PROVIDERS or ["groq", "gemini"]

        for p in providers:
            try:
                if p == "groq":
                    messages = [{"role": "system", "content": system_prompt}]
                    messages.extend(history)
                    messages.append({"role": "user", "content": question})
                    return {"text": self.ask_groq(messages), "provider": "groq", "model": MODEL_PRIMARY}
                if p == "gemini":
                    return {"text": self.ask_gemini(system_prompt, history, question), "provider": "gemini", "model": MODEL_FALLBACK}
                if p in ("openai", "gpt", "chatgpt"):
                    return {"text": self.ask_openai(system_prompt, history, question), "provider": "openai", "model": OPENAI_MODEL}
                last_err = Exception(f"Provider không hỗ trợ: {p}")
            except Exception as e:
                last_err = e
                print(f"Provider {p} failed: {e}")
                continue

        raise Exception(f"Tất cả API đều lỗi. Lỗi cuối: {last_err}")
