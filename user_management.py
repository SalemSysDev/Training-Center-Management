import tkinter as tk
from tkinter import ttk, messagebox
from mysql_manager import MySQLManager
from utils import hash_password, validate_password

class UserManagementView:
    def __init__(self, parent_frame, current_user_data=None):
        self.parent = parent_frame
        self.current_user = current_user_data
        
        # الألوان (مطابقة للثيم العام)
        self.colors = {
            "bg_main": "#eef2f3",
            "accent": "#2575fc",
            "text_dark": "#2c3e50",
            "white": "#ffffff",
            "danger": "#e74c3c",
            "success": "#2ecc71"
        }
        
        self.setup_ui()
        self.load_users()

    def setup_ui(self):
        # عنوان الصفحة
        header_frame = tk.Frame(self.parent, bg=self.colors["bg_main"])
        header_frame.pack(fill="x", pady=(0, 20))

        tk.Label(
            header_frame,
            text="إدارة المستخدمين والصلاحيات",
            font=("Segoe UI", 20, "bold"),
            bg=self.colors["bg_main"],
            fg=self.colors["text_dark"]
        ).pack(side="right")

        # --- شريط البحث (Search Bar) ---
        search_frame = tk.Frame(header_frame, bg=self.colors["bg_main"])
        search_frame.pack(side="left", padx=10)
        
        # معايير البحث
        self.search_criteria = {
            "الاسم الكامل": "full_name",
            "اسم المستخدم": "username",
            "الصلاحية": "role"
        }
        self.var_search_by = tk.StringVar(value="الاسم الكامل")
        
        tk.Label(search_frame, text="بحث بـ:", bg=self.colors["bg_main"]).pack(side="right", padx=5)
        search_combo = ttk.Combobox(search_frame, textvariable=self.var_search_by, values=list(self.search_criteria.keys()), state="readonly", width=15)
        search_combo.pack(side="right", padx=5)

        self.var_search = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.var_search, width=25)
        search_entry.pack(side="right", padx=5)
        search_entry.bind('<KeyRelease>', self.search_users) 
        
        tk.Button(
            search_frame, text="بحث", bg=self.colors["accent"], fg="white", 
            command=self.search_users
        ).pack(side="right", padx=5)
        
        tk.Button(
            search_frame, text="مسح الفلترة", bg="#e67e22", fg="white", 
            command=self.clear_filter
        ).pack(side="right", padx=5)

        tk.Button(
            search_frame, text="تحديث", bg="#95a5a6", fg="white", 
            command=self.load_users
        ).pack(side="right", padx=5)

        # --- إطار النموذج (Form Frame) ---
        self.form_frame = tk.Frame(self.parent, bg=self.colors["white"], bd=1, relief="solid")
        self.form_frame.pack(fill="x", pady=(0, 20), ipady=10)

        # متغيرات الحقول
        self.var_id = tk.StringVar()
        self.var_fullname = tk.StringVar()
        self.var_username = tk.StringVar()
        self.var_password = tk.StringVar()
        self.var_role = tk.StringVar(value="مدرب")

        # تخطيط النموذج (Grid Layout)
        # الصف الأول: الاسم الكامل + اسم المستخدم
        tk.Label(self.form_frame, text=":الاسم الكامل", bg="white", font=("Segoe UI", 10, "bold")).grid(row=0, column=3, padx=10, pady=10, sticky="e")
        ttk.Entry(self.form_frame, textvariable=self.var_fullname, width=30).grid(row=0, column=2, padx=10, pady=10)

        tk.Label(self.form_frame, text=":اسم المستخدم", bg="white", font=("Segoe UI", 10, "bold")).grid(row=0, column=1, padx=10, pady=10, sticky="e")
        ttk.Entry(self.form_frame, textvariable=self.var_username, width=25).grid(row=0, column=0, padx=10, pady=10)

        # الصف الثاني: كلمة المرور + الصلاحية
        tk.Label(self.form_frame, text=":كلمة المرور", bg="white", font=("Segoe UI", 10, "bold")).grid(row=1, column=3, padx=10, pady=10, sticky="e")
        self.entry_pass = ttk.Entry(self.form_frame, textvariable=self.var_password, width=30, show="*")
        self.entry_pass.grid(row=1, column=2, padx=10, pady=10)
        self.entry_pass.bind('<KeyRelease>', self.check_password_strength)
        
        # تسمية للتحقق من كلمة المرور
        self.lbl_pass_strength = tk.Label(self.form_frame, text="", bg="white", font=("Segoe UI", 8))
        self.lbl_pass_strength.grid(row=2, column=2, sticky="n")

        # ملاحظة صغيرة
        tk.Label(self.form_frame, text="(اتركه فارغاً عند التعديل للإبقاء على القديمة)", bg="white", fg="gray", font=("Segoe UI", 8)).grid(row=2, column=3, sticky="n")

        tk.Label(self.form_frame, text=":الصلاحية", bg="white", font=("Segoe UI", 10, "bold")).grid(row=1, column=1, padx=10, pady=10, sticky="e")
        role_cb = ttk.Combobox(self.form_frame, textvariable=self.var_role, values=["مدير", "مستخدم", "مدرب"], state="readonly", width=23)
        role_cb.grid(row=1, column=0, padx=10, pady=10)

        # أزرار التحكم
        btn_frame = tk.Frame(self.form_frame, bg="white")
        btn_frame.grid(row=3, column=0, columnspan=4, pady=15)

        self.btn_add = tk.Button(btn_frame, text="إضافة مستخدم جديد", bg=self.colors["accent"], fg="white", font=("Segoe UI", 10, "bold"), padx=15, command=self.add_user)
        self.btn_add.pack(side="right", padx=5)

        self.btn_update = tk.Button(btn_frame, text="حفظ التعديلات", bg=self.colors["success"], fg="white", font=("Segoe UI", 10, "bold"), padx=15, command=self.update_user)
        self.btn_update.pack(side="right", padx=5)
        
        self.btn_status = tk.Button(btn_frame, text="تغيير الحالة (تفعيل/تعطيل)", bg="#e67e22", fg="white", font=("Segoe UI", 10, "bold"), padx=15, command=self.toggle_user_status)
        self.btn_status.pack(side="right", padx=5)

        tk.Button(btn_frame, text="مسح الحقول", bg="#95a5a6", fg="white", font=("Segoe UI", 10), padx=10, command=self.clear_form).pack(side="right", padx=5)

        # --- قائمة المستخدمين (Treeview) ---
        tree_frame = tk.Frame(self.parent)
        tree_frame.pack(fill="both", expand=True)

        columns = ("status", "created_at", "role", "username", "fullname", "id")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
        
        # تعريف الأعمدة
        self.tree.heading("status", text="الحالة")
        self.tree.heading("created_at", text="تاريخ الإنشاء")
        self.tree.heading("role", text="الصلاحية")
        self.tree.heading("username", text="اسم المستخدم")
        self.tree.heading("fullname", text="الاسم الكامل")
        self.tree.heading("id", text="#")

        self.tree.column("status", width=100, anchor="center")
        self.tree.column("created_at", width=150, anchor="center")
        self.tree.column("role", width=100, anchor="center")
        self.tree.column("username", width=150, anchor="center")
        self.tree.column("fullname", width=200, anchor="e")
        self.tree.column("id", width=50, anchor="center")

        # شريط تمرير
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # ربط حدث النقر
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def check_password_strength(self, event=None):
        password = self.var_password.get()
        if not password:
            self.lbl_pass_strength.config(text="")
            return

        validation_msg = validate_password(password)
        if validation_msg == "Valid":
            self.lbl_pass_strength.config(text="كلمة مرور قوية ✔", fg=self.colors["success"])
        else:
            self.lbl_pass_strength.config(text=validation_msg, fg=self.colors["danger"])

    def clear_filter(self):
        self.var_search.set("")
        self.load_users()

    def search_users(self, event=None):
        keyword = self.var_search.get().strip()
        if not keyword:
            self.load_users()
            return

        search_by_display = self.var_search_by.get()
        search_column = self.search_criteria.get(search_by_display, "full_name")

        # مسح القائمة الحالية
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            with MySQLManager() as db:
                query = f"SELECT id, full_name, username, role, created_at, status FROM users WHERE {search_column} LIKE %s ORDER BY id ASC"
                users = db.fetch_all(query, (f"%{keyword}%",))
                
                for user in users:
                    status = user.get('status', 'active')
                    tag = "active" if status == "active" else "inactive"
                    
                    self.tree.insert("", "end", values=(
                        "نشط" if status == "active" else "معطل",
                        user['created_at'],
                        user['role'],
                        user['username'],
                        user['full_name'],
                        user['id']
                    ), tags=(tag,))
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل البحث {e}")

    def load_users(self):
        # مسح القائمة الحالية
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            with MySQLManager() as db:
                users = db.fetch_all("SELECT id, full_name, username, role, created_at, status FROM users ORDER BY id ASC")
                for user in users:
                    status = user.get('status', 'active')
                    # تلوين الحالة
                    tag = "active" if status == "active" else "inactive"
                    
                    self.tree.insert("", "end", values=(
                        "نشط" if status == "active" else "معطل",
                        user['created_at'],
                        user['role'],
                        user['username'],
                        user['full_name'],
                        user['id']
                    ), tags=(tag,))
            
            # إعداد الألوان للصفوف
            self.tree.tag_configure("active", foreground="green")
            self.tree.tag_configure("inactive", foreground="red")
            
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل تحميل البيانات {e}")

    def add_user(self):
        fullname = self.var_fullname.get().strip()
        username = self.var_username.get().strip()
        password = self.var_password.get().strip()
        role = self.var_role.get()

        if not fullname or not username or not password:
            messagebox.showwarning("تنبيه", "يرجى ملء جميع الحقول المطلوبة")
            return

        # التحقق من قوة كلمة المرور
        validation_msg = validate_password(password)
        if validation_msg != "Valid":
            messagebox.showerror("خطأ في كلمة المرور", validation_msg)
            return

        try:
            hashed_pw = hash_password(password)
            with MySQLManager() as db:
                # التحقق من تكرار اسم المستخدم
                if db.fetch_one("SELECT id FROM users WHERE username = %s", (username,)):
                    messagebox.showerror("خطأ", "اسم المستخدم موجود بالفعل")
                    return

                query = "INSERT INTO users (full_name, username, password, role) VALUES (%s, %s, %s, %s)"
                db.execute_update(query, (fullname, username, hashed_pw, role))
                
            messagebox.showinfo("نجاح", "تم إضافة المستخدم بنجاح")
            self.clear_form()
            self.load_users()
        except Exception as e:
            messagebox.showerror("خطأ", f":حدث خطأ أثناء الإضافة {e}")

    def update_user(self):
        user_id = self.var_id.get()
        if not user_id:
            messagebox.showwarning("تنبيه", "يرجى تحديد مستخدم من القائمة للتعديل")
            return

        fullname = self.var_fullname.get().strip()
        username = self.var_username.get().strip()
        password = self.var_password.get().strip()
        role = self.var_role.get()

        try:
            with MySQLManager() as db:
                if password:
                    # التحقق من قوة كلمة المرور الجديدة
                    validation_msg = validate_password(password)
                    if validation_msg != "Valid":
                        messagebox.showerror("خطأ في كلمة المرور", validation_msg)
                        return

                    # تحديث مع كلمة المرور
                    hashed_pw = hash_password(password)
                    query = "UPDATE users SET full_name=%s, username=%s, password=%s, role=%s WHERE id=%s"
                    params = (fullname, username, hashed_pw, role, user_id)
                else:
                    # تحديث بدون تغيير كلمة المرور
                    query = "UPDATE users SET full_name=%s, username=%s, role=%s WHERE id=%s"
                    params = (fullname, username, role, user_id)
                
                db.execute_update(query, params)
                
            messagebox.showinfo("نجاح", "تم تحديث بيانات المستخدم")
            self.clear_form()
            self.load_users()
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل التحديث {e}")

    def toggle_user_status(self):
        user_id = self.var_id.get()
        username = self.var_username.get()
        
        if not user_id:
            messagebox.showwarning("تنبيه", "يرجى تحديد مستخدم لتغيير حالته")
            return

        # حماية المستخدم الحالي من التعطيل
        if self.current_user and str(user_id) == str(self.current_user.get('id')):
            messagebox.showerror("خطأ", "لا يمكنك تعطيل حسابك الحالي الذي تستخدمه للنظام")
            return

        if username == "Salem": # حماية إضافية للمستخدم الرئيسي
            messagebox.showerror("خطأ", "لا يمكن تعطيل المدير الرئيسي للنظام")
            return

        # معرفة الحالة الحالية
        current_status = "active"
        selected_item = self.tree.selection()
        if selected_item:
            values = self.tree.item(selected_item)['values']
            # values[0] هو الحالة المعروضة (نشط/معطل)
            current_status = "active" if values[0] == "نشط" else "inactive"

        new_status = "inactive" if current_status == "active" else "active"
        action_text = "تعطيل" if new_status == "inactive" else "تفعيل"

        if messagebox.askyesno("تأكيد الإجراء", f"هل أنت متأكد من {action_text} حساب المستخدم {username}؟"):
            try:
                with MySQLManager() as db:
                    db.execute_update("UPDATE users SET status = %s WHERE id = %s", (new_status, user_id))
                
                messagebox.showinfo("نجاح", f"تم {action_text} الحساب بنجاح")
                self.clear_form()
                self.load_users()
            except Exception as e:
                messagebox.showerror("خطأ", f"فشل تغيير الحالة: {e}")

    def on_tree_select(self, event):
        selected_item = self.tree.selection()
        if selected_item:
            values = self.tree.item(selected_item)['values']
            # values: (status, created_at, role, username, fullname, id)
            self.var_id.set(values[5])
            self.var_fullname.set(values[4])
            self.var_username.set(values[3])
            self.var_role.set(values[2])
            self.var_password.set("") # لا نعرض كلمة المرور المشفرة

    def clear_form(self):
        self.var_id.set("")
        self.var_fullname.set("")
        self.var_username.set("")
        self.var_password.set("")
        self.var_role.set("مدرب")
        if self.tree.selection():
            self.tree.selection_remove(*self.tree.selection())
