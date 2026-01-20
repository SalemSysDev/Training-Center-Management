import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
from mysql_manager import MySQLManager
from datetime import date
from tkcalendar import DateEntry
from utils import validate_email, validate_libyan_phone

class StudentManagementView:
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
        self.load_students()

    def setup_ui(self):
        # عنوان الصفحة
        header_frame = tk.Frame(self.parent, bg=self.colors["bg_main"])
        header_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(
            header_frame,
            text="إدارة المتدربين",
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
            "رقم الهوية": "national_id"
        }
        self.var_search_by = tk.StringVar(value="الاسم")
        search_combo = ttk.Combobox(search_frame, textvariable=self.var_search_by, values=list(self.search_criteria.keys()), state="readonly", width=12)
        search_combo.pack(side="left", padx=5)

        self.var_search = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.var_search, width=25)
        search_entry.pack(side="left", padx=5)
        search_entry.bind('<KeyRelease>', self.search_student)
        
        tk.Button(
            search_frame, text="بحث", bg=self.colors["accent"], fg="white", 
            command=self.search_student
        ).pack(side="left")
        
        tk.Button(
            search_frame, text="مسح الفلترة", bg="#e67e22", fg="white", 
            command=self.clear_filter
        ).pack(side="left", padx=5)

        tk.Button(
            search_frame, text="تحديث", bg="#95a5a6", fg="white", 
            command=self.load_students
        ).pack(side="left", padx=5)

        tk.Button(
            search_frame, text="تصدير CSV", bg="#27ae60", fg="white", 
            command=self.export_csv
        ).pack(side="left", padx=5)

        tk.Button(
            search_frame, text="استيراد CSV", bg="#f39c12", fg="white", 
            command=self.import_csv
        ).pack(side="left", padx=5)

        tk.Button(
            search_frame, text="عرض الدورات المتاحة", bg="#8e44ad", fg="white", 
            command=self.show_available_courses
        ).pack(side="left", padx=5)

        # --- إطار النموذج (Form Frame) ---
        self.form_frame = tk.Frame(self.parent, bg=self.colors["white"], bd=1, relief="solid")
        self.form_frame.pack(fill="x", pady=(0, 20), ipady=10)

        # متغيرات الحقول
        self.var_id = tk.StringVar()
        self.var_name = tk.StringVar()
        self.var_phone = tk.StringVar()
        self.var_email = tk.StringVar()
        self.var_national_id = tk.StringVar()
        self.var_address = tk.StringVar()
        self.var_interest = tk.StringVar()
        self.var_gender = tk.StringVar() # جديد

        # تخطيط النموذج
        # الصف 1
        tk.Label(self.form_frame, text=":اسم المتدرب", bg="white", font=("Segoe UI", 10, "bold")).grid(row=0, column=5, padx=5, pady=10, sticky="e")
        ttk.Entry(self.form_frame, textvariable=self.var_name, width=25).grid(row=0, column=4, padx=5, pady=10)

        tk.Label(self.form_frame, text=":رقم الهاتف", bg="white", font=("Segoe UI", 10, "bold")).grid(row=0, column=3, padx=5, pady=10, sticky="e")
        ttk.Entry(self.form_frame, textvariable=self.var_phone, width=20).grid(row=0, column=2, padx=5, pady=10)

        tk.Label(self.form_frame, text=":البريد الإلكتروني", bg="white", font=("Segoe UI", 10, "bold")).grid(row=0, column=1, padx=5, pady=10, sticky="e")
        ttk.Entry(self.form_frame, textvariable=self.var_email, width=25).grid(row=0, column=0, padx=5, pady=10)

        # الصف 2
        tk.Label(self.form_frame, text=":رقم الهوية", bg="white", font=("Segoe UI", 10, "bold")).grid(row=1, column=5, padx=5, pady=10, sticky="e")
        ttk.Entry(self.form_frame, textvariable=self.var_national_id, width=25).grid(row=1, column=4, padx=5, pady=10)

        tk.Label(self.form_frame, text=":الجنس", bg="white", font=("Segoe UI", 10, "bold")).grid(row=1, column=3, padx=5, pady=10, sticky="e")
        gender_combo = ttk.Combobox(self.form_frame, textvariable=self.var_gender, values=["ذكر", "أنثى"], state="readonly", width=18)
        gender_combo.grid(row=1, column=2, padx=5, pady=10)

        tk.Label(self.form_frame, text=":العنوان", bg="white", font=("Segoe UI", 10, "bold")).grid(row=1, column=1, padx=5, pady=10, sticky="e")
        ttk.Entry(self.form_frame, textvariable=self.var_address, width=25).grid(row=1, column=0, padx=5, pady=10)

        # الصف 3
        tk.Label(self.form_frame, text=":تاريخ الميلاد", bg="white", font=("Segoe UI", 10, "bold")).grid(row=2, column=5, padx=5, pady=10, sticky="e")
        self.cal_birth_date = DateEntry(self.form_frame, width=20, background='darkblue', foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.cal_birth_date.grid(row=2, column=4, padx=5, pady=10)

        tk.Label(self.form_frame, text=":المؤهل العلمي", bg="white", font=("Segoe UI", 10, "bold")).grid(row=2, column=3, padx=5, pady=10, sticky="e")
        qualifications = ["طالب", "باحث عن عمل", "ثانوي", "دبلوم متوسط", "دبلوم عالي", "بكالوريوس"]
        ttk.Combobox(self.form_frame, textvariable=self.var_interest, values=qualifications, state="readonly", width=23).grid(row=2, column=2, padx=5, pady=10)

        tk.Label(self.form_frame, text=":تاريخ التسجيل", bg="white", font=("Segoe UI", 10, "bold")).grid(row=2, column=1, padx=5, pady=10, sticky="e")
        self.cal_reg_date = DateEntry(self.form_frame, width=20, background='darkblue', foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.cal_reg_date.grid(row=2, column=0, padx=5, pady=10)

        # أزرار التحكم
        btn_frame = tk.Frame(self.form_frame, bg="white")
        btn_frame.grid(row=3, column=0, columnspan=6, pady=15)

        self.btn_add = tk.Button(btn_frame, text="إضافة متدرب", bg=self.colors["accent"], fg="white", font=("Segoe UI", 10, "bold"), padx=15, command=self.add_student)
        self.btn_add.pack(side="right", padx=5)

        self.btn_update = tk.Button(btn_frame, text="تحديث البيانات", bg=self.colors["success"], fg="white", font=("Segoe UI", 10, "bold"), padx=15, command=self.update_student)
        self.btn_update.pack(side="right", padx=5)
        
        self.btn_delete = tk.Button(btn_frame, text="حذف المتدرب", bg=self.colors["danger"], fg="white", font=("Segoe UI", 10, "bold"), padx=15, command=self.delete_student)
        self.btn_delete.pack(side="right", padx=5)

        tk.Button(btn_frame, text="تفريغ الحقول", bg="#95a5a6", fg="white", font=("Segoe UI", 10), padx=10, command=self.clear_form).pack(side="right", padx=5)

        # --- قائمة الطلاب (Treeview) ---
        tree_frame = tk.Frame(self.parent)
        tree_frame.pack(fill="both", expand=True)

        columns = ("reg_date", "interest", "birth_date", "address", "gender", "national_id", "email", "phone", "name", "id")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
        
        self.tree.heading("id", text="#")
        self.tree.heading("name", text="الاسم")
        self.tree.heading("phone", text="الهاتف")
        self.tree.heading("email", text="البريد")
        self.tree.heading("national_id", text="رقم الهوية")
        self.tree.heading("gender", text="الجنس")
        self.tree.heading("address", text="العنوان")
        self.tree.heading("birth_date", text="تاريخ الميلاد")
        self.tree.heading("interest", text="المؤهل")
        self.tree.heading("reg_date", text="تاريخ التسجيل")

        self.tree.column("id", width=40, anchor="center")
        self.tree.column("name", width=150, anchor="e")
        self.tree.column("phone", width=100, anchor="center")
        self.tree.column("email", width=150, anchor="center")
        self.tree.column("national_id", width=100, anchor="center")
        self.tree.column("gender", width=80, anchor="center")
        self.tree.column("address", width=150, anchor="e")
        self.tree.column("birth_date", width=100, anchor="center")
        self.tree.column("interest", width=100, anchor="center")
        self.tree.column("reg_date", width=100, anchor="center")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def clear_filter(self):
        self.var_search.set("")
        self.load_students()

    def load_students(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            with MySQLManager() as db:
                # ترتيب تصاعدي (ASC) بدلاً من تنازلي
                query = "SELECT * FROM students ORDER BY id ASC"
                students = db.fetch_all(query)
                for s in students:
                    # إدراج البيانات بنفس ترتيب الأعمدة المعكوس
                    self.tree.insert("", "end", values=(
                        s['registration_date'], s['interest'], s.get('birth_date', ''), s['address'], s.get('gender', ''),
                        s['national_id'], s['email'], s['phone'], s['name'], s['id']
                    ))
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل تحميل البيانات {e}")

    def search_student(self, event=None):
        keyword = self.var_search.get().strip()
        if not keyword:
            self.load_students()
            return

        search_by_display = self.var_search_by.get()
        search_column = self.search_criteria.get(search_by_display, "name")

        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            with MySQLManager() as db:
                # البحث بناءً على العمود المختار
                query = f"SELECT * FROM students WHERE {search_column} LIKE %s"
                param = f"%{keyword}%"
                students = db.fetch_all(query, (param,))
                for s in students:
                    self.tree.insert("", "end", values=(
                        s['registration_date'], s['interest'], s.get('birth_date', ''), s['address'], s.get('gender', ''),
                        s['national_id'], s['email'], s['phone'], s['name'], s['id']
                    ))
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل البحث {e}")

    def calculate_age(self, birth_date):
        today = date.today()
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        return age

    def add_student(self):
        name = self.var_name.get().strip()
        phone = self.var_phone.get().strip()
        
        if not name or not phone:
            messagebox.showwarning("تنبيه", "الاسم ورقم الهاتف حقول إلزامية")
            return

        # التحقق من رقم الهاتف
        if not validate_libyan_phone(phone):
            messagebox.showwarning("تنبيه", "رقم الهاتف غير صحيح. يجب أن يتكون من 10 أرقام ويبدأ بـ 091, 092, 093, أو 094")
            return

        # التحقق من البريد الإلكتروني
        email = self.var_email.get().strip()
        if email and not validate_email(email):
            messagebox.showwarning("تنبيه", "صيغة البريد الإلكتروني غير صحيحة")
            return

        # التحقق من العمر
        birth_date = self.cal_birth_date.get_date()
        age = self.calculate_age(birth_date)
        if age < 16:
             messagebox.showwarning("تنبيه", "عمر المتدرب يجب أن يكون 16 عاماً فما فوق")
             return

        try:
            with MySQLManager() as db:
                # التحقق من رقم الهوية إذا وجد
                nid = self.var_national_id.get().strip()
                if nid:
                    if db.fetch_one("SELECT id FROM students WHERE national_id = %s", (nid,)):
                        messagebox.showerror("خطأ", "رقم الهوية مسجل مسبقاً")
                        return

                query = """
                    INSERT INTO students (name, phone, email, national_id, address, interest, gender, birth_date, registration_date)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                params = (
                    name, phone, self.var_email.get(), nid, 
                    self.var_address.get(), self.var_interest.get(), self.var_gender.get(),
                    birth_date,
                    self.cal_reg_date.get_date()
                )
                db.execute_update(query, params)
                
            messagebox.showinfo("نجاح", "تم إضافة الطالب بنجاح")
            self.clear_form()
            self.load_students()
        except Exception as e:
            messagebox.showerror("خطأ", f":حدث خطأ {e}")

    def update_student(self):
        student_id = self.var_id.get()
        if not student_id:
            messagebox.showwarning("تنبيه", "يرجى تحديد طالب للتعديل")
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

        # التحقق من العمر
        birth_date = self.cal_birth_date.get_date()
        age = self.calculate_age(birth_date)
        if age < 16:
             messagebox.showwarning("تنبيه", "عمر المتدرب يجب أن يكون 16 عاماً فما فوق")
             return

        try:
            with MySQLManager() as db:
                query = """
                    UPDATE students 
                    SET name=%s, phone=%s, email=%s, national_id=%s, address=%s, interest=%s, gender=%s, birth_date=%s, registration_date=%s
                    WHERE id=%s
                """
                params = (
                    self.var_name.get(), self.var_phone.get(), self.var_email.get(), 
                    self.var_national_id.get(), self.var_address.get(), self.var_interest.get(), self.var_gender.get(),
                    birth_date,
                    self.cal_reg_date.get_date(),
                    student_id
                )
                db.execute_update(query, params)
                
            messagebox.showinfo("نجاح", "تم تحديث بيانات الطالب")
            self.clear_form()
            self.load_students()
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل التحديث {e}")

    def delete_student(self):
        student_id = self.var_id.get()
        if not student_id:
            messagebox.showwarning("تنبيه", "يرجى تحديد طالب للحذف")
            return

        if messagebox.askyesno("تأكيد", "هل أنت متأكد من حذف هذا الطالب؟ سيتم حذف جميع سجلاته."):
            try:
                with MySQLManager() as db:
                    db.execute_update("DELETE FROM students WHERE id = %s", (student_id,))
                
                messagebox.showinfo("نجاح", "تم حذف الطالب")
                self.clear_form()
                self.load_students()
            except Exception as e:
                messagebox.showerror("خطأ", f":فشل الحذف {e}")

    def on_tree_select(self, event):
        selected_item = self.tree.selection()
        if selected_item:
            values = self.tree.item(selected_item)['values']
            # values: (reg_date, interest, birth_date, address, gender, national_id, email, phone, name, id)
            if len(values) >= 10:
                student_id = values[9]
                self.var_id.set(student_id)
                
                # جلب البيانات من قاعدة البيانات لضمان صحة التنسيق (خصوصاً رقم الهاتف)
                try:
                    with MySQLManager() as db:
                        s = db.fetch_one("SELECT * FROM students WHERE id=%s", (student_id,))
                        if s:
                            self.var_name.set(s['name'])
                            self.var_phone.set(s['phone']) # يأتي كسلسلة نصية صحيحة
                            self.var_email.set(s['email'] if s['email'] else "")
                            self.var_national_id.set(s['national_id'] if s['national_id'] else "")
                            self.var_gender.set(s['gender'] if s['gender'] else "")
                            self.var_address.set(s['address'] if s['address'] else "")
                            self.var_interest.set(s['interest'] if s['interest'] else "")
                            
                            if s['birth_date']:
                                self.cal_birth_date.set_date(s['birth_date'])
                            
                            if s['registration_date']:
                                self.cal_reg_date.set_date(s['registration_date'])
                except Exception as e:
                    # في حال فشل الاتصال، نستخدم القيم من الجدول كاحتياطي
                    self.var_name.set(values[8])
                    # إصلاح محتمل لرقم الهاتف
                    phone_val = str(values[7])
                    if len(phone_val) == 9 and phone_val.startswith('9'):
                        phone_val = '0' + phone_val
                    self.var_phone.set(phone_val)
                    
                    self.var_email.set(values[6])
                    self.var_national_id.set(values[5])
                    self.var_gender.set(values[4])
                    self.var_address.set(values[3])
                    
                    if values[2]:
                        self.cal_birth_date.set_date(values[2])
                    self.var_interest.set(values[1])
                    if values[0]:
                        self.cal_reg_date.set_date(values[0])

    def clear_form(self):
        self.var_id.set("")
        self.var_name.set("")
        self.var_phone.set("")
        self.var_email.set("")
        self.var_national_id.set("")
        self.var_address.set("")
        self.var_interest.set("")
        self.var_gender.set("")
        self.cal_reg_date.set_date(date.today())
        self.cal_birth_date.set_date(date(2000, 1, 1))
        if self.tree.selection():
            self.tree.selection_remove(*self.tree.selection())

    def export_csv(self):
        try:
            file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
            if not file_path:
                return

            with MySQLManager() as db:
                students = db.fetch_all("SELECT * FROM students")
            
            with open(file_path, mode='w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file)
                # كتابة العناوين
                writer.writerow(["ID", "Name", "Phone", "Email", "National ID", "Address", "Interest", "Gender", "Birth Date", "Registration Date"])
                # كتابة البيانات
                for s in students:
                    writer.writerow([
                        s['id'], s['name'], s['phone'], s['email'], 
                        s['national_id'], s['address'], s['interest'], s.get('gender', ''), s.get('birth_date', ''), s['registration_date']
                    ])
            
            messagebox.showinfo("نجاح", "تم تصدير البيانات بنجاح")
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل التصدير {e}")

    def import_csv(self):
        try:
            file_path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
            if not file_path:
                return

            with open(file_path, mode='r', encoding='utf-8-sig') as file:
                reader = csv.DictReader(file)
                # التحقق من الأعمدة المطلوبة
                required_columns = ["Name", "Phone"]
                if not all(col in reader.fieldnames for col in required_columns):
                    messagebox.showerror("خطأ", "ملف CSV يجب أن يحتوي على الأعمدة: Name, Phone")
                    return

                with MySQLManager() as db:
                    count = 0
                    for row in reader:
                        # Check if exists
                        if db.fetch_one("SELECT id FROM students WHERE name=%s AND phone=%s", (row['Name'], row['Phone'])):
                            continue
                        
                        query = """
                            INSERT INTO students (name, phone, email, national_id, address, interest, gender, birth_date, registration_date)
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, CURRENT_DATE)
                        """
                        params = (
                            row.get("Name"), row.get("Phone"), row.get("Email", ""), 
                            row.get("National ID", ""), row.get("Address", ""), row.get("Interest", ""), row.get("Gender", ""),
                            row.get("Birth Date", None)
                        )
                        db.execute_update(query, params)
                        count += 1
                    
                    messagebox.showinfo("نجاح", f"تم استيراد {count} طالب بنجاح")
                    self.load_students()

        except Exception as e:
            messagebox.showerror("خطأ", f"فشل الاستيراد: {e}")


    def show_available_courses(self):
        # نافذة منبثقة لعرض الدورات المتاحة
        top = tk.Toplevel(self.parent)
        top.title("الدورات المتاحة للتسجيل")
        top.geometry("700x400")
        
        # توسيط النافذة
        x = self.parent.winfo_rootx() + 50
        y = self.parent.winfo_rooty() + 50
        top.geometry(f"+{x}+{y}")

        tk.Label(top, text="قائمة الدورات المتاحة حالياً", font=("Segoe UI", 14, "bold"), fg=self.colors["accent"]).pack(pady=10)

        # جدول الدورات
        columns = ("status_text", "remaining", "capacity", "enrolled", "price", "course_name")
        tree = ttk.Treeview(top, columns=columns, show="headings")
        
        tree.heading("course_name", text="اسم الدورة")
        tree.heading("price", text="السعر")
        tree.heading("enrolled", text="المسجلين")
        tree.heading("capacity", text="السعة الكلية")
        tree.heading("remaining", text="المقاعد المتبقية")
        tree.heading("status_text", text="حالة الدورة")

        tree.column("course_name", width=200, anchor="e")
        tree.column("price", width=80, anchor="center")
        tree.column("enrolled", width=80, anchor="center")
        tree.column("capacity", width=80, anchor="center")
        tree.column("remaining", width=100, anchor="center")
        tree.column("status_text", width=100, anchor="center")
        
        tree.pack(fill="both", expand=True, padx=10, pady=10)

        try:
            with MySQLManager() as db:
                # جلب الدورات المفتوحة فقط
                courses = db.fetch_all("SELECT id, course_name, price, capacity FROM courses WHERE status = 'open' OR status = 'مفتوحة'")
                
                for c in courses:
                    c_id = c['id']
                    capacity = c['capacity']
                    
                    # حساب المسجلين
                    count_res = db.fetch_one("SELECT COUNT(*) as cnt FROM enrollments WHERE course_id = %s", (c_id,))
                    enrolled = count_res['cnt'] if count_res else 0
                    
                    remaining = capacity - enrolled
                    
                    # تلوين الصف وتحديد النص
                    tag = "available"
                    status_text = "متاحة"
                    
                    if remaining <= 0:
                        tag = "full"
                        status_text = "ممتلئة"
                    elif remaining <= 3:
                        tag = "warning"
                        status_text = "متاحة (قليلة)"
                        
                    tree.insert("", "end", values=(
                        status_text, remaining, capacity, enrolled, c['price'], c['course_name']
                    ), tags=(tag,))
            
            tree.tag_configure("full", background="#e74c3c", foreground="white") # أحمر للممتلئة
            tree.tag_configure("warning", background="#f39c12", foreground="white") # برتقالي للقريبة من الامتلاء
            tree.tag_configure("available", background="#2ecc71", foreground="white") # أخضر للمتاحة

        except Exception as e:
            messagebox.showerror("خطأ", f"فشل تحميل الدورات: {e}")

        tk.Button(top, text="إغلاق", command=top.destroy, width=15).pack(pady=10)

    def clear_form(self):
        self.var_id.set("")
        self.var_name.set("")
        self.var_phone.set("")
        self.var_email.set("")
        self.var_national_id.set("")
        self.var_address.set("")
        self.var_interest.set("")
        self.cal_reg_date.set_date(date.today())
        self.cal_birth_date.set_date(date(2000, 1, 1))
        if self.tree.selection():
            self.tree.selection_remove(*self.tree.selection())
