import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser
import os
from PIL import Image, ImageTk
from mysql_manager import MySQLManager
from utils import check_password, hash_password, validate_password

class SettingsView:
    def __init__(self, parent_frame, user_data):
        self.parent = parent_frame
        self.user_data = user_data
        
        # الألوان
        self.colors = {
            "bg_main": "#eef2f3",
            "accent": "#2575fc",
            "text_dark": "#2c3e50",
            "white": "#ffffff",
            "danger": "#e74c3c",
            "success": "#2ecc71"
        }
        
        self.setup_ui()

    def setup_ui(self):
        # العنوان الصفحة
        header_frame = tk.Frame(self.parent, bg=self.colors["bg_main"])
        header_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(
            header_frame,
            text="الإعدادات",
            font=("Segoe UI", 20, "bold"),
            bg=self.colors["bg_main"],
            fg=self.colors["text_dark"]
        ).pack(side="right")

        # --- قسم تغيير كلمة المرور ---
        pass_frame = tk.LabelFrame(self.parent, text="تغيير كلمة المرور", bg=self.colors["white"], font=("Segoe UI", 12, "bold"), padx=20, pady=20)
        pass_frame.pack(fill="x", pady=10)

        self.var_current_pass = tk.StringVar()
        self.var_new_pass = tk.StringVar()
        self.var_confirm_pass = tk.StringVar()

        # الحقول
        tk.Label(pass_frame, text=":كلمة المرور الحالية", bg="white", font=("Segoe UI", 10)).grid(row=0, column=1, padx=10, pady=10, sticky="e")
        ttk.Entry(pass_frame, textvariable=self.var_current_pass, show="*", width=30).grid(row=0, column=0, padx=10, pady=10)

        tk.Label(pass_frame, text=":كلمة المرور الجديدة", bg="white", font=("Segoe UI", 10)).grid(row=1, column=1, padx=10, pady=10, sticky="e")
        self.entry_new_pass = ttk.Entry(pass_frame, textvariable=self.var_new_pass, show="*", width=30)
        self.entry_new_pass.grid(row=1, column=0, padx=10, pady=10)
        self.entry_new_pass.bind('<KeyRelease>', self.check_password_strength)

        # تسمية للتحقق من كلمة المرور
        self.lbl_pass_strength = tk.Label(pass_frame, text="", bg="white", font=("Segoe UI", 8))
        self.lbl_pass_strength.grid(row=2, column=0, sticky="n")

        tk.Label(pass_frame, text=":تأكيد كلمة المرور", bg="white", font=("Segoe UI", 10)).grid(row=3, column=1, padx=10, pady=10, sticky="e")
        ttk.Entry(pass_frame, textvariable=self.var_confirm_pass, show="*", width=30).grid(row=3, column=0, padx=10, pady=10)

        # زر الحفظ
        tk.Button(
            pass_frame, text="تحديث كلمة المرور", bg=self.colors["accent"], fg="white",
            font=("Segoe UI", 10, "bold"), command=self.change_password
        ).grid(row=4, column=0, columnspan=2, pady=20)

        # --- قسم معلومات النظام ---
        info_frame = tk.LabelFrame(self.parent, text="حول النظام", bg=self.colors["white"], font=("Segoe UI", 12, "bold"), padx=20, pady=20)
        info_frame.pack(fill="x", pady=10)

        tk.Label(info_frame, text="نظام إدارة مراكز التدريب", bg="white", font=("Segoe UI", 14, "bold"), fg=self.colors["accent"]).pack()
        tk.Label(info_frame, text="الإصدار 1.0", bg="white", font=("Segoe UI", 10)).pack()
        
        tk.Label(info_frame, text="تم التطوير بواسطة: Salem Developer", bg="white", font=("Segoe UI", 10, "bold"), fg="#555").pack(pady=(10, 2))
        
        # أيقونة GitHub مع الرابط
        github_icon_path = os.path.join(os.path.dirname(__file__), 'assets', 'github.png')
        if os.path.exists(github_icon_path):
            try:
                img = Image.open(github_icon_path)
                img = img.resize((30, 30), Image.Resampling.LANCZOS)
                self.github_photo = ImageTk.PhotoImage(img)
                
                link_frame = tk.Frame(info_frame, bg="white", cursor="hand2")
                link_frame.pack(pady=(0, 10))
                
                icon_lbl = tk.Label(link_frame, image=self.github_photo, bg="white", cursor="hand2")
                icon_lbl.pack(side="left", padx=5)
                
                text_lbl = tk.Label(link_frame, text="SalemSysDev", bg="white", font=("Segoe UI", 10, "underline"), fg="blue", cursor="hand2")
                text_lbl.pack(side="left")
                
                # ربط الحدث لكلا العنصرين
                for widget in (link_frame, icon_lbl, text_lbl):
                    widget.bind("<Button-1>", lambda e: webbrowser.open("https://github.com/SalemSysDev"))
            except Exception as e:
                print(f"Error loading github icon: {e}")
                # Fallback if image fails
                link = tk.Label(info_frame, text="https://github.com/SalemSysDev", bg="white", font=("Segoe UI", 10, "underline"), fg="blue", cursor="hand2")
                link.pack(pady=(0, 10))
                link.bind("<Button-1>", lambda e: webbrowser.open("https://github.com/SalemSysDev"))
    def check_password_strength(self, event=None):
        password = self.var_new_pass.get()
        if not password:
            self.lbl_pass_strength.config(text="")
            return

        validation_msg = validate_password(password)
        if validation_msg == "Valid":
            self.lbl_pass_strength.config(text="كلمة مرور قوية ✔", fg=self.colors["success"])
        else:
            self.lbl_pass_strength.config(text=validation_msg, fg=self.colors["danger"])

    def change_password(self):
        current_pass = self.var_current_pass.get()
        new_pass = self.var_new_pass.get()
        confirm_pass = self.var_confirm_pass.get()
        
        # التحقق من قوة كلمة المرور
        validation_msg = validate_password(new_pass)
        if validation_msg != "Valid":
            messagebox.showerror("خطأ في كلمة المرور", validation_msg)
            return
        
        if not current_pass or not new_pass or not confirm_pass:
            messagebox.showwarning("تنبيه", "يرجى ملء جميع الحقول")
            return
            
        if new_pass != confirm_pass:
            messagebox.showerror("خطأ", "كلمة المرور الجديدة وتأكيدها غير متطابقين")
            return
            
        username = self.user_data.get('username')
        if not username:
            messagebox.showerror("خطأ", "تعذر تحديد المستخدم الحالي")
            return

        try:
            with MySQLManager() as db:
                # 1. التحقق من كلمة المرور الحالية
                user = db.fetch_one("SELECT password FROM users WHERE username = %s", (username,))
                if not user:
                    messagebox.showerror("خطأ", "المستخدم غير موجود")
                    return
                    
                if not check_password(current_pass, user['password']):
                    messagebox.showerror("خطأ", "كلمة المرور الحالية غير صحيحة")
                    return
                
                # 2. تحديث كلمة المرور
                new_hashed = hash_password(new_pass)
                db.execute_update("UPDATE users SET password = %s WHERE username = %s", (new_hashed, username))
                
                messagebox.showinfo("نجاح", "تم تغيير كلمة المرور بنجاح")
                
                # تفريغ الحقول
                self.var_current_pass.set("")
                self.var_new_pass.set("")
                self.var_confirm_pass.set("")
                
        except Exception as e:
            messagebox.showerror("خطأ", f":حدث خطأ أثناء التحديث {e}")
