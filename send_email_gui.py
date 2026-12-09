# -*- coding: utf-8 -*-
"""
Chương trình gửi email qua Gmail SMTP (hỗ trợ tiếng Việt + tệp đính kèm)
Giao diện: Tkinter | Giao thức: SMTP + STARTTLS (cổng 587)
Đăng nhập bằng App Password: https://myaccount.google.com/apppasswords
"""
import mimetypes
import os
import smtplib
import ssl
import threading
import tkinter as tk
from email.message import EmailMessage
from tkinter import filedialog, messagebox, ttk

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587


class EmailApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gửi Email qua Gmail - SMTP")
        self.geometry("640x600")
        self.attachments = []
        self._build_ui()

    def _build_ui(self):
        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(1, weight=1)

        ttk.Label(frm, text="Gmail người gửi:").grid(row=0, column=0, sticky="w", pady=4)
        self.ent_user = ttk.Entry(frm)
        self.ent_user.grid(row=0, column=1, sticky="ew", pady=4)

        ttk.Label(frm, text="App Password:").grid(row=1, column=0, sticky="w", pady=4)
        self.ent_pass = ttk.Entry(frm, show="*")
        self.ent_pass.grid(row=1, column=1, sticky="ew", pady=4)

        ttk.Label(frm, text="Người nhận:").grid(row=2, column=0, sticky="w", pady=4)
        self.ent_to = ttk.Entry(frm)
        self.ent_to.grid(row=2, column=1, sticky="ew", pady=4)
        ttk.Label(frm, text="(nhiều địa chỉ cách nhau bằng dấu phẩy)",
                  foreground="gray").grid(row=3, column=1, sticky="w")

        ttk.Label(frm, text="Tiêu đề:").grid(row=4, column=0, sticky="w", pady=4)
        self.ent_subject = ttk.Entry(frm)
        self.ent_subject.grid(row=4, column=1, sticky="ew", pady=4)

        ttk.Label(frm, text="Nội dung:").grid(row=5, column=0, sticky="nw", pady=4)
        self.txt_body = tk.Text(frm, height=12, wrap="word", font=("Segoe UI", 10))
        self.txt_body.grid(row=5, column=1, sticky="nsew", pady=4)
        frm.rowconfigure(5, weight=1)

        ttk.Label(frm, text="Tệp đính kèm:").grid(row=6, column=0, sticky="nw", pady=4)
        self.lst_files = tk.Listbox(frm, height=4)
        self.lst_files.grid(row=6, column=1, sticky="ew", pady=4)

        btns = ttk.Frame(frm)
        btns.grid(row=7, column=1, sticky="w", pady=4)
        ttk.Button(btns, text="Thêm tệp...", command=self.add_files).pack(side="left", padx=(0, 6))
        ttk.Button(btns, text="Xoá tệp đã chọn", command=self.remove_file).pack(side="left")

        self.btn_send = ttk.Button(frm, text="GỬI EMAIL", command=self.on_send)
        self.btn_send.grid(row=8, column=1, sticky="e", pady=10)

        self.status = tk.StringVar(value="Sẵn sàng.")
        ttk.Label(frm, textvariable=self.status, foreground="blue").grid(
            row=9, column=0, columnspan=2, sticky="w")

    def add_files(self):
        for p in filedialog.askopenfilenames(title="Chọn tệp đính kèm"):
            if p not in self.attachments:
                self.attachments.append(p)
                self.lst_files.insert("end", os.path.basename(p))

    def remove_file(self):
        for i in reversed(self.lst_files.curselection()):
            self.lst_files.delete(i)
            del self.attachments[i]

    def build_message(self, user, to_list, subject, body):
        msg = EmailMessage()  # mặc định UTF-8 -> hỗ trợ tiếng Việt
        msg["From"] = user
        msg["To"] = ", ".join(to_list)
        msg["Subject"] = subject
        msg.set_content(body)
        for path in self.attachments:
            ctype, encoding = mimetypes.guess_type(path)
            if ctype is None or encoding is not None:
                ctype = "application/octet-stream"
            maintype, subtype = ctype.split("/", 1)
            with open(path, "rb") as f:
                msg.add_attachment(f.read(), maintype=maintype, subtype=subtype,
                                   filename=os.path.basename(path))
        return msg

    def on_send(self):
        user = self.ent_user.get().strip()
        pwd = self.ent_pass.get().replace(" ", "").strip()
        to_list = [a.strip() for a in self.ent_to.get().split(",") if a.strip()]
        subject = self.ent_subject.get().strip()
        body = self.txt_body.get("1.0", "end").rstrip()

        if not (user and pwd and to_list):
            messagebox.showwarning("Thiếu thông tin", "Nhập Gmail, App Password và người nhận.")
            return
        self.btn_send.config(state="disabled")
        self.status.set("Đang gửi...")
        threading.Thread(target=self._send_worker,
                         args=(user, pwd, to_list, subject, body), daemon=True).start()

    def _send_worker(self, user, pwd, to_list, subject, body):
        try:
            msg = self.build_message(user, to_list, subject, body)
            ctx = ssl.create_default_context()
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=30) as s:
                s.ehlo()
                s.starttls(context=ctx)
                s.ehlo()
                s.login(user, pwd)
                s.send_message(msg)
            self.after(0, self._done, True, "Gửi thành công!")
        except smtplib.SMTPAuthenticationError:
            self.after(0, self._done, False, "Sai Gmail hoặc App Password.")
        except Exception as e:
            self.after(0, self._done, False, f"Lỗi: {e}")

    def _done(self, ok, text):
        self.btn_send.config(state="normal")
        self.status.set(text)
        (messagebox.showinfo if ok else messagebox.showerror)("Kết quả", text)


if __name__ == "__main__":
    EmailApp().mainloop()
