import os
import datetime

# Các thư mục và file hệ thống/dữ liệu không cần thiết phải đưa vào Context Code
IGNORE_DIRS = {
    '.git', 'node_modules', 'data', 'uploads', 
    '.gemini', '__pycache__', '.pytest_cache', 'venv', 'logs', '.NHAP'
}

IGNORE_FILES = {
    'package-lock.json', 'export_context.py', 'TAO_CONTEXT.bat', 
    '.DS_Store', 'DAT_ANH_VAO_DAY.txt'
}

# Các đuôi file không thể đọc định dạng Text hoặc không mang giá trị cấu trúc Code
IGNORE_EXTS = {
    '.png', '.jpg', '.jpeg', '.gif', '.webp', '.mp4', '.mp3', 
    '.zip', '.rar', '.pdf', '.docx', '.xlsx', '.sqlite', '.sqlite3', 
    '.db', '.ttf', '.woff', '.woff2', '.eot', '.svg', '.ico', '.log'
}

def generate_context():
    # Khởi tạo tên file với ngày giờ hiện tại
    now = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    output_filename = f"context_{now}.txt"
    
    ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
    
    print(f"Đang phân tích mã nguồn tại: {ROOT_DIR}")
    
    with open(output_filename, "w", encoding="utf-8") as outfile:
        outfile.write("="*80 + "\n")
        outfile.write(f"PROJECT CONTEXT EXPORT - {now}\n")
        outfile.write("Tổng hợp toàn bộ Source Code dự án cho AI Assistant\n")
        outfile.write("="*80 + "\n\n")
        
        # 1. TRÍCH XUẤT CẤU TRÚC THƯ MỤC
        outfile.write("DIRECTORY STRUCTURE:\n")
        outfile.write("-" * 40 + "\n")
        for root, dirs, files in os.walk(ROOT_DIR):
            # Lọc bỏ các thư mục không cần thiết
            dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
            
            level = root.replace(ROOT_DIR, '').count(os.sep)
            indent = ' ' * 4 * level
            
            # Chỉ in tên thư mục gốc hoặc các thư mục con
            if root != ROOT_DIR:
                outfile.write(f"{indent}{os.path.basename(root)}/\n")
            else:
                outfile.write(f"📦 [Project Root]/\n")
            
            subindent = ' ' * 4 * (level + 1)
            for f in sorted(files):
                if f not in IGNORE_FILES:
                    outfile.write(f"{subindent}{f}\n")
        
        outfile.write("\n\n")
        outfile.write("="*80 + "\n")
        outfile.write("FILE CONTENTS\n")
        outfile.write("="*80 + "\n\n")
        
        # 2. TRÍCH XUẤT NỘI DUNG TỪNG FILE CODE
        for root, dirs, files in os.walk(ROOT_DIR):
            dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
            for f in sorted(files):
                if f in IGNORE_FILES:
                    continue
                
                # Kiểm tra đuôi file xem có trong danh sách cấm không
                ext = os.path.splitext(f)[1].lower()
                if ext in IGNORE_EXTS:
                    continue
                
                filepath = os.path.join(root, f)
                rel_path = os.path.relpath(filepath, ROOT_DIR)
                
                outfile.write("-" * 80 + "\n")
                outfile.write(f"📄 FILE: {rel_path}\n")
                outfile.write("-" * 80 + "\n")
                
                try:
                    with open(filepath, "r", encoding="utf-8") as infile:
                        content = infile.read()
                        outfile.write(content)
                        if not content.endswith('\n'):
                            outfile.write("\n")
                except Exception as e:
                    outfile.write(f"[Lỗi không thể đọc nội dung file: {e}]\n")
                
                outfile.write("\n\n")
                
    print(f"✅ Đã tạo file Code Context thành công: {output_filename}")
    print(f"Lưu lượng dữ liệu sãn sàng copy để cấp cho AI.")

if __name__ == "__main__":
    generate_context()
