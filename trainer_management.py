import tkinter as tk
from tkinter import ttk, messagebox
from mysql_manager import MySQLManager
from utils import validate_email, validate_libyan_phone

class TrainerManagementView:
    def __init__(self, parent_frame):
        self.parent = parent_frame
        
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
        self.load_trainers()

    def setup_ui(self):
        # عنوان الصفحة
        header_frame = tk.Frame(self.parent, bg=self.colors["bg_main"])
        header_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(
            header_frame,
            text="إدارة المدربين",
            font=("Segoe UI", 20, "bold"),
            bg=self.colors["bg_main"],
            fg=self.colors["text_dark"]
        ).pack(side="right")

        # --- شريط البحث ---
        search_frame = tk.Frame(header_frame, bg=self.colors["bg_main"])
        search_frame.pack(side="left", padx=10)
        
        # قائمة اختيار نوع البحث
        self.search_criteria = {
            "الاسم": "name",
            "رقم الهاتف": "phone",
            "التخصص": "specialization"
        }
        self.var_search_by = tk.StringVar(value="الاسم")
        search_combo = ttk.Combobox(search_frame, textvariable=self.var_search_by, values=list(self.search_criteria.keys()), state="readonly", width=12)
        search_combo.pack(side="left", padx=5)

        self.var_search = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.var_search, width=25)
        search_entry.pack(side="left", padx=5)
        search_entry.bind('<KeyRelease>', self.search_trainer)
        
        tk.Button(
            search_frame, text="بحث", bg=self.colors["accent"], fg="white", 
            command=self.search_trainer
        ).pack(side="left")
        
        tk.Button(
            search_frame, text="مسح الفلترة", bg="#e67e22", fg="white", 
            command=self.clear_filter
        ).pack(side="left", padx=5)

        tk.Button(
            search_frame, text="تحديث", bg="#95a5a6", fg="white", 
            command=self.load_trainers
        ).pack(side="left", padx=5)

        # --- إطار النموذج (Form Frame) ---
        self.form_frame = tk.Frame(self.parent, bg=self.colors["white"], bd=1, relief="solid")
        self.form_frame.pack(fill="x", pady=(0, 20), ipady=10)

        # متغيرات الحقول
        self.var_id = tk.StringVar()
        self.var_name = tk.StringVar()
        self.var_phone = tk.StringVar()
        self.var_email = tk.StringVar()
        self.var_specialization = tk.StringVar()
        self.var_gender = tk.StringVar() # جديد
        # Bio is text area, handled differently

        # تخطيط النموذج
        # الصف 1
        tk.Label(self.form_frame, text=":اسم المدرب", bg="white", font=("Segoe UI", 10, "bold")).grid(row=0, column=5, padx=5, pady=10, sticky="e")
        ttk.Entry(self.form_frame, textvariable=self.var_name, width=25).grid(row=0, column=4, padx=5, pady=10)

        tk.Label(self.form_frame, text=":رقم الهاتف", bg="white", font=("Segoe UI", 10, "bold")).grid(row=0, column=3, padx=5, pady=10, sticky="e")
        ttk.Entry(self.form_frame, textvariable=self.var_phone, width=20).grid(row=0, column=2, padx=5, pady=10)

        tk.Label(self.form_frame, text=":البريد الإلكتروني", bg="white", font=("Segoe UI", 10, "bold")).grid(row=0, column=1, padx=5, pady=10, sticky="e")
        ttk.Entry(self.form_frame, textvariable=self.var_email, width=25).grid(row=0, column=0, padx=5, pady=10)

        # الصف 2
        tk.Label(self.form_frame, text=":التخصص", bg="white", font=("Segoe UI", 10, "bold")).grid(row=1, column=5, padx=5, pady=10, sticky="e")
        ttk.Entry(self.form_frame, textvariable=self.var_specialization, width=25).grid(row=1, column=4, padx=5, pady=10)

        tk.Label(self.form_frame, text=":الجنس", bg="white", font=("Segoe UI", 10, "bold")).grid(row=1, column=3, padx=5, pady=10, sticky="e")
        gender_combo = ttk.Combobox(self.form_frame, textvariable=self.var_gender, values=["ذكر", "أنثى"], state="readonly", width=18)
        gender_combo.grid(row=1, column=2, padx=5, pady=10)

        tk.Label(self.form_frame, text=":نبذة مختصرة", bg="white", font=("Segoe UI", 10, "bold")).grid(row=2, column=5, padx=5, pady=10, sticky="ne")
        self.txt_bio = tk.Text(self.form_frame, height=3, width=40, font=("Segoe UI", 9))
        self.txt_bio.grid(row=2, column=0, columnspan=5, padx=5, pady=10, sticky="w")

        # أزرار التحكم
        btn_frame = tk.Frame(self.form_frame, bg="white")
        btn_frame.grid(row=3, column=0, columnspan=6, pady=15)

        self.btn_add = tk.Button(btn_frame, text="إضافة مدرب", bg=self.colors["accent"], fg="white", font=("Segoe UI", 10, "bold"), padx=15, command=self.add_trainer)
        self.btn_add.pack(side="right", padx=5)

        self.btn_update = tk.Button(btn_frame, text="تحديث البيانات", bg=self.colors["success"], fg="white", font=("Segoe UI", 10, "bold"), padx=15, command=self.update_trainer)
        self.btn_update.pack(side="right", padx=5)
        
        self.btn_delete = tk.Button(btn_frame, text="حذف المدرب", bg=self.colors["danger"], fg="white", font=("Segoe UI", 10, "bold"), padx=15, command=self.delete_trainer)
        self.btn_delete.pack(side="right", padx=5)

        tk.Button(btn_frame, text="تفريغ الحقول", bg="#95a5a6", fg="white", font=("Segoe UI", 10), padx=10, command=self.clear_form).pack(side="right", padx=5)

        # --- قائمة المدربين (Treeview) ---
        tree_frame = tk.Frame(self.parent)
        tree_frame.pack(fill="both", expand=True)

        # ترتيب الأعمدة معكوس (من اليسار لليمين في الكود، لكن سيظهر اليمين لليسار في الواجهة)
        columns = ("bio", "specialization", "gender", "email", "phone", "name", "id")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
        
        self.tree.heading("id", text="#")
        self.tree.heading("name", text="الاسم")
        self.tree.heading("phone", text="الهاتف")
        self.tree.heading("email", text="البريد")
        self.tree.heading("gender", text="الجنس")
        self.tree.heading("specialization", text="التخصص")
        self.tree.heading("bio", text="نبذة")

        self.tree.column("id", width=40, anchor="center")
        self.tree.column("name", width=150, anchor="e")
        self.tree.column("phone", width=100, anchor="center")
        self.tree.column("email", width=150, anchor="center")
        self.tree.column("gender", width=80, anchor="center")
        self.tree.column("specialization", width=150, anchor="center")
        self.tree.column("bio", width=200, anchor="e")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def clear_filter(self):
        self.var_search.set("")
        self.load_trainers()

    def load_trainers(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            with MySQLManager() as db:
                query = "SELECT * FROM trainers ORDER BY id ASC"
                trainers = db.fetch_all(query)
                for t in trainers:
                    self.tree.insert("", "end", values=(
                        t['bio'], t['specialization'], t.get('gender', ''), t['email'], 
                        t['phone'], t['name'], t['id']
                    ))
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل تحميل البيانات {e}")

    def search_trainer(self, event=None):
        keyword = self.var_search.get().strip()
        if not keyword:
            self.load_trainers()
            return

        search_by_display = self.var_search_by.get()
        search_column = self.search_criteria.get(search_by_display, "name")

        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            with MySQLManager() as db:
                query = f"SELECT * FROM trainers WHERE {search_column} LIKE %s"
                param = f"%{keyword}%"
                trainers = db.fetch_all(query, (param,))
                for t in trainers:
                    self.tree.insert("", "end", values=(
                        t['bio'], t['specialization'], t.get('gender', ''), t['email'], 
                        t['phone'], t['name'], t['id']
                    ))
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل البحث {e}")

    def add_trainer(self):
        name = self.var_name.get().strip()
        phone = self.var_phone.get().strip()
        
        if not name:
            messagebox.showwarning("تنبيه", "اسم المدرب حقل إلزامي")
            return

        # التحقق من رقم الهاتف
        if phone and not validate_libyan_phone(phone):
            messagebox.showwarning("تنبيه", "رقم الهاتف غير صحيح. يجب أن يتكون من 10 أرقام ويبدأ بـ 091, 092, 093, أو 094")
            return

        # التحقق من البريد الإلكتروني
        email = self.var_email.get().strip()
        if email and not validate_email(email):
            messagebox.showwarning("تنبيه", "صيغة البريد الإلكتروني غير صحيحة")
            return

        try:
            with MySQLManager() as db:
                query = """
                    INSERT INTO trainers (name, phone, email, specialization, gender, bio)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """
                params = (
                    name, phone, self.var_email.get(), 
                    self.var_specialization.get(), self.var_gender.get(), self.txt_bio.get("1.0", tk.END).strip()
                )
                db.execute_update(query, params)
                
            messagebox.showinfo("نجاح", "تم إضافة المدرب بنجاح")
            self.clear_form()
            self.load_trainers()
        except Exception as e:
            messagebox.showerror("خطأ", f":حدث خطأ {e}")

    def update_trainer(self):
        trainer_id = self.var_id.get()
        if not trainer_id:
            messagebox.showwarning("تنبيه", "يرجى تحديد مدرب للتعديل")
            return
            
        # التحقق من رقم الهاتف
        phone = self.var_phone.get().strip()
        if phone and not validate_libyan_phone(phone):
            messagebox.showwarning("تنبيه", "رقم الهاتف غير صحيح. يجب أن يتكون من 10 أرقام ويبدأ بـ 091, 092, 093, أو 094")
            return

        # التحقق من البريد الإلكتروني
        email = self.var_email.get().strip()
        if email and not validate_email(email):
            messagebox.showwarning("تنبيه", "صيغة البريد الإلكتروني غير صحيحة")
            return

        try:
            with MySQLManager() as db:
                query = """
                    UPDATE trainers 
                    SET name=%s, phone=%s, email=%s, specialization=%s, gender=%s, bio=%s
                    WHERE id=%s
                """
                params = (
                    self.var_name.get(), self.var_phone.get(), self.var_email.get(),
                    self.var_specialization.get(), self.var_gender.get(), self.txt_bio.get("1.0", tk.END).strip(),
                    trainer_id
                )
                db.execute_update(query, params)
                
            messagebox.showinfo("نجاح", "تم تحديث بيانات المدرب")
            self.clear_form()
            self.load_trainers()
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل التحديث {e}")

    def delete_trainer(self):
        trainer_id = self.var_id.get()
        if not trainer_id:
            messagebox.showwarning("تنبيه", "يرجى تحديد مدرب للحذف")
            return

        if messagebox.askyesno("تأكيد", "هل أنت متأكد من حذف هذا المدرب؟"):
            try:
                with MySQLManager() as db:
                    # قد يكون هناك قيود مفتاح أجنبي مع الدورات، لذا يجب الانتباه
                    # في setup_database جعلنا ON DELETE SET NULL للدورات، لذا الحذف آمن
                    db.execute_update("DELETE FROM trainers WHERE id = %s", (trainer_id,))
                
                messagebox.showinfo("نجاح", "تم حذف المدرب")
                self.clear_form()
                self.load_trainers()
            except Exception as e:
                messagebox.showerror("خطأ", f":فشل الحذف {e}")

    def on_tree_select(self, event):
        selected_item = self.tree.selection()
        if selected_item:
            values = self.tree.item(selected_item)['values']
            # values: (bio, specialization, gender, email, phone, name, id)
            self.var_id.set(values[6])
            self.var_name.set(values[5])
            self.var_phone.set(values[4])
            self.var_email.set(values[3])
            self.var_gender.set(values[2])
            self.var_specialization.set(values[1])
            
            self.txt_bio.delete("1.0", tk.END)
            self.txt_bio.insert("1.0", values[0])

    def clear_form(self):
        self.var_id.set("")
        self.var_name.set("")
        self.var_phone.set("")
        self.var_email.set("")
        self.var_gender.set("")
        self.var_specialization.set("")
        self.txt_bio.delete("1.0", tk.END)
        if self.tree.selection():
            self.tree.selection_remove(*self.tree.selection())
