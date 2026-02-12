# Mddoc Paste

**Mddoc Paste** là một công cụ chạy ngầm trên Windows giúp bạn dán văn bản Markdown vào các ứng dụng Rich Text (như MS Word, Outlook, Google Docs) mà không thay đổi định dạng.

## Tính năng
- Chạy ngầm (không console).
- Dùng phím tắt `Ctrl + Alt + V`.
- Tự động convert Markdown từ Clipboard sang HTML (CF_HTML) và paste ngay lập tức.

## Cài đặt (Development)
1. Cài đặt Python 3.
2. Cài đặt dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Chạy công cụ:
   ```bash
   python zerog_paste.py
   ```

## Đóng gói (Build EXE)
Chạy file `build.bat` để tạo file thực thi duy nhất trong thư mục `dist/MddocPaste.exe`.

---
*Lưu ý: Tool cần quyền Administrator để hoạt động chính xác vì cần hook phím tắt hệ thống.*
