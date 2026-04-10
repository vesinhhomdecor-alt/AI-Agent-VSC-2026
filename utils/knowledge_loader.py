# ---------------------------------------------------------
# Internal module
# ---------------------------------------------------------
import os
from pathlib import Path

def load_all_knowledge():
    """
    Đọc tất cả các file .txt trong thư mục knowledge và ghép lại thành một chuỗi.
    Đây là cách đơn giản nhất để nạp dữ liệu cho AI Agent.
    """
    knowledge_dir = Path("knowledge")
    combined_path = knowledge_dir / "knowledge.txt"
    if combined_path.exists():
        try:
            with open(combined_path, "r", encoding="utf-8") as f:
                return f.read().strip()
        except Exception as e:
            print(f"Không thể đọc file {combined_path}: {e}")
            return ""

    all_text = []
    
    if not knowledge_dir.exists():
        return ""
        
    for txt_file in knowledge_dir.glob("*.txt"):
        if txt_file.name.lower() == "huong_dan.txt":
            continue
        try:
            with open(txt_file, "r", encoding="utf-8") as f:
                content = f.read().strip()
                all_text.append(f"--- Nội dung từ {txt_file.name} ---")
                all_text.append(content)
                all_text.append("\n")
        except Exception as e:
            print(f"Không thể đọc file {txt_file}: {e}")
            
    return "\n".join(all_text)
