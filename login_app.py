
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import time
import os
from utils import check_password
from mysql_manager import MySQLManager

class LoginApp:
    def __init__(self, root):
        self.root = root
        self.root.title("نظام تسجيل الدخول ")
        self.root.geometry("900x600")
        self.root.resizable(False, False)

       
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        
        self.colors = {
            "bg_main": "#eef2f3",       
            "accent": "#2575fc",        
            "accent_dark": "#1a5bca",   
            "text_primary": "#333333",  
            "text_secondary": "#666666",
            "white": "#ffffff",
            "error": "#e74c3c"         
        }
        
        self.root.configure(bg=self.colors["bg_main"])
        
        
        self.assets_dir = os.path.join(os.path.dirname(__file__), 'assets')
        
        possible_bg_images = ['secure-login.png', 'login-page.png', 'login_bg.png']
        self.bg_image_path = None
        for img_name in possible_bg_images:
            path = os.path.join(self.assets_dir, img_name)
            if os.path.exists(path):
                self.bg_image_path = path
                break
        
        self.user_icon_path = os.path.join(self.assets_dir, 'user_icon.png')
        self.username_field_icon_path = os.path.join(self.assets_dir, 'user (3).png')
        self.password_field_icon_path = os.path.join(self.assets_dir, 'padlock.png')

        
        self.setup_styles()
        self.create_main_layout()
        
    def setup_styles(self):
        
        self.style.configure(
            "Login.TButton",
            font=("Segoe UI", 11, "bold"),
            background=self.colors["accent"],
            foreground=self.colors["white"],
            borderwidth=0,
            focuscolor="none"
        )
        self.style.map(
            "Login.TButton",
            background=[('active', self.colors["accent_dark"])]
        )
        
        
        self.style.configure(
            "Login.TEntry",
            fieldbackground=self.colors["white"],
            borderwidth=1,
            relief="solid"
        )

    def create_main_layout(self):
        
        self.main_frame = tk.Frame(
            self.root, 
            bg=self.colors["white"], 
            bd=1, 
            relief="solid"
        )
        self.main_frame.place(relx=0.5, rely=0.5, anchor="center", width=850, height=550)

       
        self.left_frame = tk.Frame(self.main_frame, bg=self.colors["accent"], width=425, height=550)
        self.left_frame.pack(side="left", fill="both")
        self.left_frame.pack_propagate(False)

        self.load_left_image()

       
        self.right_frame = tk.Frame(self.main_frame, bg=self.colors["white"], width=425, height=550)
        self.right_frame.pack(side="right", fill="both", expand=True)
        
        self.create_login_form()
        self.create_clock_widget()

    def load_left_image(self):
        if self.bg_image_path:
            try:
                img = Image.open(self.bg_image_path)
                
                img = img.resize((425, 550), Image.Resampling.LANCZOS)
                self.bg_photo = ImageTk.PhotoImage(img)
                
                label = tk.Label(self.left_frame, image=self.bg_photo, bg=self.colors["accent"], bd=0)
                label.pack(fill="both", expand=True)
            except Exception as e:
                print(f"Error loading image: {e}")
                self.show_fallback_text()
        else:
            self.show_fallback_text()

    def show_fallback_text(self):
        tk.Label(
            self.left_frame, 
            text="مرحباً بعودتك!", 
            font=("Segoe UI", 28, "bold"), 
            fg=self.colors["white"], 
            bg=self.colors["accent"]
        ).pack(expand=True)

    def load_small_icon(self, path):
        if os.path.exists(path):
            try:
                img = Image.open(path)
                img = img.resize((20, 20), Image.Resampling.LANCZOS)
                return ImageTk.PhotoImage(img)
            except:
                return None
        return None

    def create_login_form(self):
       
        self.user_small_icon = self.load_small_icon(self.username_field_icon_path)
        self.pass_small_icon = self.load_small_icon(self.password_field_icon_path)

        
        
        form_container = tk.Frame(self.right_frame, bg=self.colors["white"])
        form_container.place(relx=0.5, rely=0.45, anchor="center", width=320)

        
        if os.path.exists(self.user_icon_path):
            try:
                img = Image.open(self.user_icon_path)
                img = img.resize((90, 90), Image.Resampling.LANCZOS)
                self.icon_photo = ImageTk.PhotoImage(img)
                tk.Label(form_container, image=self.icon_photo, bg=self.colors["white"], bd=0).pack(pady=(0, 15))
            except:
                pass
        
        tk.Label(
            form_container, 
            text="تسجيل دخول الأعضاء", 
            font=("Segoe UI", 22, "bold"), 
            bg=self.colors["white"], 
            fg=self.colors["text_primary"]
        ).pack(pady=(0, 30))

        
        tk.Label(
            form_container, 
            text="اسم المستخدم", 
            font=("Segoe UI", 10, "bold"), 
            bg=self.colors["white"], 
            fg=self.colors["text_secondary"]
        ).pack(anchor="e", pady=(0, 5))
        
        
        user_frame = tk.Frame(form_container, bg=self.colors["white"])
        user_frame.pack(fill="x", pady=(0, 15))

        if self.user_small_icon:
            tk.Label(user_frame, image=self.user_small_icon, bg=self.colors["white"]).pack(side="right", padx=(5, 0))

        self.username_entry = ttk.Entry(user_frame, font=("Segoe UI", 11), justify="right", style="Login.TEntry")
        self.username_entry.pack(side="right", fill="x", expand=True, ipady=5)

        
        tk.Label(
            form_container, 
            text="كلمة المرور", 
            font=("Segoe UI", 10, "bold"), 
            bg=self.colors["white"], 
            fg=self.colors["text_secondary"]
        ).pack(anchor="e", pady=(0, 5))
        
        
        pass_frame = tk.Frame(form_container, bg=self.colors["white"])
        pass_frame.pack(fill="x", pady=(0, 5))

        if self.pass_small_icon:
            tk.Label(pass_frame, image=self.pass_small_icon, bg=self.colors["white"]).pack(side="right", padx=(5, 0))

        self.password_entry = ttk.Entry(pass_frame, font=("Segoe UI", 11), show="*", justify="right", style="Login.TEntry")
        self.password_entry.pack(side="right", fill="x", expand=True, ipady=5)

        
        self.show_password_var = tk.BooleanVar()
        show_pass_chk = tk.Checkbutton(
            form_container, 
            text="إظهار كلمة المرور", 
            variable=self.show_password_var, 
            command=self.toggle_password,
            bg=self.colors["white"],
            activebackground=self.colors["white"],
            font=("Segoe UI", 9),
            fg=self.colors["text_secondary"],
            bd=0,
            justify="right"
        )
        show_pass_chk.pack(anchor="e", pady=(0, 20)) 

        
        self.error_label = tk.Label(
            form_container, 
            text="", 
            font=("Segoe UI", 9), 
            bg=self.colors["white"], 
            fg=self.colors["error"]
        )
        self.error_label.pack(pady=(0, 10))

        
        login_btn = ttk.Button(
            form_container, 
            text="تسجيل الدخول", 
            command=self.login_action, 
            style="Login.TButton",
            cursor="hand2"
        )
        login_btn.pack(fill="x", ipady=5, pady=(0, 20)) 

    def create_clock_widget(self):
        
        self.clock_frame = tk.Frame(self.right_frame, bg=self.colors["white"])
        self.clock_frame.pack(side="bottom", pady=30)
        
        self.time_label = tk.Label(
            self.clock_frame, 
            font=("Segoe UI", 12, "bold"), 
            bg=self.colors["white"], 
            fg=self.colors["accent"]
        )
        self.time_label.pack()
        
        self.date_label = tk.Label(
            self.clock_frame, 
            font=("Segoe UI", 9), 
            bg=self.colors["white"], 
            fg=self.colors["text_secondary"]
        )
        self.date_label.pack()
        
        self.update_clock()

    def update_clock(self):
        now = time.strftime("%I:%M:%S %p") # 12-hour format
        date = time.strftime("%A, %d %B %Y")
        self.time_label.config(text=now)
        self.date_label.config(text=date)
        self.root.after(1000, self.update_clock)

    def toggle_password(self):
        if self.show_password_var.get():
            self.password_entry.config(show="")
        else:
            self.password_entry.config(show="*")

    def login_action(self):
       
        self.error_label.config(text="")
        
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        
        if not username or not password:
            self.error_label.config(text="⚠ يرجى إدخال اسم المستخدم وكلمة المرور")
            return
            
        try:
            with MySQLManager() as db:
                
                query = "SELECT id, password, full_name, role, username, status FROM users WHERE username = %s"
                result = db.fetch_one(query, (username,))
                
                if result:
                    
                    if result.get('status') == 'inactive':
                        self.error_label.config(text="⚠ هذا الحساب معطل. يرجى مراجعة المسؤول.", fg=self.colors["error"])
                        return

                    stored_password_hash = result['password']
                    
                    
                    if check_password(password, stored_password_hash):
                        self.error_label.config(text="تم تسجيل الدخول بنجاح! جاري التحويل...", fg="green")
                        print(f"Login successful for: {username}")
                        
                       
                        self.root.destroy()
                        self.open_main_dashboard(result)
                    else:
                        self.error_label.config(text="⚠ كلمة المرور غير صحيحة", fg=self.colors["error"])
                else:
                    self.error_label.config(text="⚠ اسم المستخدم غير موجود", fg=self.colors["error"])
                    
        except Exception as e:
            print(f"Login Error: {e}")
            self.error_label.config(text="⚠ حدث خطأ في الاتصال بقاعدة البيانات", fg=self.colors["error"])

    def open_main_dashboard(self, user_data):
        from main_dashboard import MainDashboard
        root = tk.Tk()
        app = MainDashboard(root, user_data)
        root.mainloop()

if __name__ == "__main__":
    root = tk.Tk()
  
    window_width = 900
    window_height = 600
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    center_x = int(screen_width/2 - window_width/2)
    center_y = int(screen_height/2 - window_height/2)
    root.geometry(f'{window_width}x{window_height}+{center_x}+{center_y}')
    
    app = LoginApp(root)
    root.mainloop()
