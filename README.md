# SMTP Email Client (Python + Tkinter)

Chương trình gửi email qua Gmail SMTP, có giao diện, hỗ trợ tiếng Việt và tệp đính kèm.

## Tính năng
- Giao diện đồ hoạ (Tkinter)
- Gửi email có tiếng Việt (UTF-8)
- Đính kèm nhiều tệp
- Kết nối `smtp.gmail.com:587`, mã hoá bằng STARTTLS trước khi đăng nhập

## Yêu cầu
- Python 3.8 trở lên (không cần cài thêm thư viện)
- Tài khoản Gmail đã bật xác minh 2 bước và đã tạo App Password tại https://myaccount.google.com/apppasswords

## Cách chạy
1. Nhập Gmail người gửi và App Password
2. Nhập người nhận, tiêu đề, nội dung
3. Bấm "Thêm tệp..." để đính kèm (nếu cần)
4. Bấm "GỬI EMAIL"

## Luồng SMTP trong chương trình
EHLO → STARTTLS → EHLO → AUTH (login) → MAIL FROM → RCPT TO → DATA → QUIT
