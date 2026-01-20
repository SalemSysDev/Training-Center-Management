import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from mysql_manager import MySQLManager
from datetime import date
from tkcalendar import DateEntry

class CourseManagementView:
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
        
        # قاموس لربط أسماء المدربين بمعرفاتهم
        self.trainers_map = {} 
        
        self.setup_ui()
        self.load_trainers_combo() # تحميل قائمة المدربين أولاً
        self.load_courses()

    def setup_ui(self):
        # عنوان الصفحة
        header_frame = tk.Frame(self.parent, bg=self.colors["bg_main"])
        header_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(
            header_frame,
            text="إدارة الدورات التدريبية",
            font=("Segoe UI", 20, "bold"),
            bg=self.colors["bg_main"],
            fg=self.colors["text_dark"]
        ).pack(side="right")

        # --- شريط البحث ---
        search_frame = tk.Frame(header_frame, bg=self.colors["bg_main"])
        search_frame.pack(side="left", padx=10)
        
        # قائمة اختيار نوع البحث
        self.search_criteria = {
            "اسم الدورة": "c.course_name",
            "اسم المدرب": "t.name"
        }
        self.var_search_by = tk.StringVar(value="اسم الدورة")
        search_combo = ttk.Combobox(search_frame, textvariable=self.var_search_by, values=list(self.search_criteria.keys()), state="readonly", width=15)
        search_combo.pack(side="left", padx=5)

        self.var_search = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.var_search, width=25)
        search_entry.pack(side="left", padx=5)
        search_entry.bind('<KeyRelease>', self.search_course)
        
        tk.Button(
            search_frame, text="بحث", bg=self.colors["accent"], fg="white", 
            command=self.search_course
        ).pack(side="left")
        
        tk.Button(
            search_frame, text="مسح الفلترة", bg="#e67e22", fg="white", 
            command=self.clear_filter
        ).pack(side="left", padx=5)

        tk.Button(
            search_frame, text="تحديث", bg="#95a5a6", fg="white", 
            command=self.load_courses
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
            search_frame, text="قائمة الطلاب PDF", bg="#e74c3c", fg="white", 
            command=self.export_pdf_roster
        ).pack(side="left", padx=5)

        # --- إطار النموذج (Form Frame) ---
        self.form_frame = tk.Frame(self.parent, bg=self.colors["white"], bd=1, relief="solid")
        self.form_frame.pack(fill="x", pady=(0, 20), ipady=10)

        # متغيرات الحقول
        self.var_id = tk.StringVar()
        self.var_name = tk.StringVar()
        self.var_start_date = tk.StringVar()
        self.var_end_date = tk.StringVar()
        self.var_price = tk.DoubleVar(value=0.0)
        self.var_capacity = tk.IntVar(value=20)
        self.var_status = tk.StringVar(value="مفتوحة")
        self.var_gender_limit = tk.StringVar(value="مختلطة")
        self.var_trainer_name = tk.StringVar()

        # تخطيط النموذج
        # الصف 1: اسم الدورة، المدرب، الحالة
        tk.Label(self.form_frame, text="اسم الدورة:", bg="white", font=("Segoe UI", 10, "bold")).grid(row=0, column=5, padx=5, pady=10, sticky="e")
        ttk.Entry(self.form_frame, textvariable=self.var_name, width=25).grid(row=0, column=4, padx=5, pady=10)

        tk.Label(self.form_frame, text="المدرب:", bg="white", font=("Segoe UI", 10, "bold")).grid(row=0, column=3, padx=5, pady=10, sticky="e")
        self.combo_trainer = ttk.Combobox(self.form_frame, textvariable=self.var_trainer_name, width=23)
        self.combo_trainer.grid(row=0, column=2, padx=5, pady=10)
        self.combo_trainer.bind('<KeyRelease>', self.filter_trainers)

        tk.Label(self.form_frame, text="الحالة:", bg="white", font=("Segoe UI", 10, "bold")).grid(row=0, column=1, padx=5, pady=10, sticky="e")
        ttk.Combobox(self.form_frame, textvariable=self.var_status, values=["مفتوحة", "مغلقة", "منتهية"], state="readonly", width=23).grid(row=0, column=0, padx=5, pady=10)

        # الصف 2: تاريخ البدء، تاريخ الانتهاء، السعر
        tk.Label(self.form_frame, text="تاريخ البدء:", bg="white", font=("Segoe UI", 10, "bold")).grid(row=1, column=5, padx=5, pady=10, sticky="e")
        self.cal_start_date = DateEntry(self.form_frame, width=22, background='darkblue', foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.cal_start_date.grid(row=1, column=4, padx=5, pady=10)

        tk.Label(self.form_frame, text="تاريخ الانتهاء:", bg="white", font=("Segoe UI", 10, "bold")).grid(row=1, column=3, padx=5, pady=10, sticky="e")
        self.cal_end_date = DateEntry(self.form_frame, width=22, background='darkblue', foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.cal_end_date.grid(row=1, column=2, padx=5, pady=10)

        tk.Label(self.form_frame, text="السعر:", bg="white", font=("Segoe UI", 10, "bold")).grid(row=1, column=1, padx=5, pady=10, sticky="e")
        ttk.Entry(self.form_frame, textvariable=self.var_price, width=25).grid(row=1, column=0, padx=5, pady=10)

        # الصف 3: السعة، التصنيف
        tk.Label(self.form_frame, text="السعة (عدد الطلاب):", bg="white", font=("Segoe UI", 10, "bold")).grid(row=2, column=5, padx=5, pady=10, sticky="e")
        ttk.Entry(self.form_frame, textvariable=self.var_capacity, width=25).grid(row=2, column=4, padx=5, pady=10)

        tk.Label(self.form_frame, text="تصنيف الدورة:", bg="white", font=("Segoe UI", 10, "bold")).grid(row=2, column=3, padx=5, pady=10, sticky="e")
        ttk.Combobox(self.form_frame, textvariable=self.var_gender_limit, values=["مختلطة", "ذكور فقط", "إناث فقط"], state="readonly", width=23).grid(row=2, column=2, padx=5, pady=10)

        # الصف 4: الوصف
        tk.Label(self.form_frame, text="وصف الدورة:", bg="white", font=("Segoe UI", 10, "bold")).grid(row=3, column=5, padx=5, pady=10, sticky="ne")
        self.txt_desc = tk.Text(self.form_frame, height=3, width=70, font=("Segoe UI", 9))
        self.txt_desc.grid(row=3, column=0, columnspan=5, padx=5, pady=10, sticky="w")

        # أزرار التحكم
        btn_frame = tk.Frame(self.form_frame, bg="white")
        btn_frame.grid(row=4, column=0, columnspan=6, pady=15)

        self.btn_add = tk.Button(btn_frame, text="إضافة دورة", bg=self.colors["accent"], fg="white", font=("Segoe UI", 10, "bold"), padx=15, command=self.add_course)
        self.btn_add.pack(side="right", padx=5)

        self.btn_update = tk.Button(btn_frame, text="تحديث البيانات", bg=self.colors["success"], fg="white", font=("Segoe UI", 10, "bold"), padx=15, command=self.update_course)
        self.btn_update.pack(side="right", padx=5)
        
        self.btn_delete = tk.Button(btn_frame, text="حذف الدورة", bg=self.colors["danger"], fg="white", font=("Segoe UI", 10, "bold"), padx=15, command=self.delete_course)
        self.btn_delete.pack(side="right", padx=5)

        tk.Button(btn_frame, text="تفريغ الحقول", bg="#95a5a6", fg="white", font=("Segoe UI", 10), padx=10, command=self.clear_form).pack(side="right", padx=5)

        # --- قائمة الدورات (Treeview) ---
        tree_frame = tk.Frame(self.parent)
        tree_frame.pack(fill="both", expand=True)

        # ترتيب الأعمدة معكوس
        columns = ("gender", "status", "capacity", "price", "end", "start", "trainer", "name", "id")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
        
        self.tree.heading("id", text="#")
        self.tree.heading("name", text="اسم الدورة")
        self.tree.heading("trainer", text="المدرب")
        self.tree.heading("start", text="تاريخ البدء")
        self.tree.heading("end", text="تاريخ الانتهاء")
        self.tree.heading("price", text="السعر")
        self.tree.heading("capacity", text="السعة")
        self.tree.heading("status", text="الحالة")
        self.tree.heading("gender", text="التصنيف")

        self.tree.column("id", width=40, anchor="center")
        self.tree.column("name", width=150, anchor="e")
        self.tree.column("trainer", width=120, anchor="center")
        self.tree.column("start", width=90, anchor="center")
        self.tree.column("end", width=90, anchor="center")
        self.tree.column("price", width=80, anchor="center")
        self.tree.column("capacity", width=60, anchor="center")
        self.tree.column("status", width=80, anchor="center")
        self.tree.column("gender", width=80, anchor="center")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def filter_trainers(self, event):
        # تجاهل مفاتيح التنقل والاختيار
        if event.keysym in ['Up', 'Down', 'Left', 'Right', 'Return', 'BackSpace', 'Escape']:
            return

        typed = self.var_trainer_name.get()
        
        if typed == '':
            data = list(self.trainers_map.keys())
        else:
            data = [item for item in self.trainers_map.keys() if typed.lower() in item.lower()]
        
        self.combo_trainer['values'] = data
        # فتح القائمة تلقائياً عند الكتابة (اختياري، قد يكون مزعجاً للبعض لذا تركته مغلقاً ليفتحه المستخدم)
        # self.combo_trainer.event_generate('<Down>')

    def load_trainers_combo(self):
        try:
            with MySQLManager() as db:
                trainers = db.fetch_all("SELECT id, name FROM trainers")
                self.trainers_map = {t['name']: t['id'] for t in trainers}
                self.combo_trainer['values'] = list(self.trainers_map.keys())
        except Exception as e:
            print(f"Error loading trainers: {e}")

    def clear_filter(self):
        self.var_search.set("")
        self.load_courses()

    def load_courses(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            with MySQLManager() as db:
                # نستخدم LEFT JOIN لجلب اسم المدرب بدلاً من رقمه
                query = """
                    SELECT c.*, t.name as trainer_name 
                    FROM courses c 
                    LEFT JOIN trainers t ON c.trainer_id = t.id 
                    ORDER BY c.id ASC
                """
                courses = db.fetch_all(query)
                for c in courses:
                    trainer_display = c['trainer_name'] if c['trainer_name'] else "غير محدد"
                    gender_dis = c.get('gender_limit', 'مختلطة')
                    self.tree.insert("", "end", values=(
                        gender_dis, c['status'], c['capacity'], c['price'], 
                        c['end_date'], c['start_date'], trainer_display, 
                        c['course_name'], c['id'], c['description']
                    ))
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل تحميل البيانات {e}")

    def search_course(self, event=None):
        keyword = self.var_search.get().strip()
        if not keyword:
            self.load_courses()
            return

        search_by_display = self.var_search_by.get()
        search_column = self.search_criteria.get(search_by_display, "c.course_name")

        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            with MySQLManager() as db:
                query = f"""
                    SELECT c.*, t.name as trainer_name 
                    FROM courses c 
                    LEFT JOIN trainers t ON c.trainer_id = t.id 
                    WHERE {search_column} LIKE %s
                """
                param = f"%{keyword}%"
                courses = db.fetch_all(query, (param,))
                for c in courses:
                    trainer_display = c['trainer_name'] if c['trainer_name'] else "غير محدد"
                    gender_dis = c.get('gender_limit', 'مختلطة')
                    self.tree.insert("", "end", values=(
                        gender_dis, c['status'], c['capacity'], c['price'], 
                        c['end_date'], c['start_date'], trainer_display, 
                        c['course_name'], c['id'], c['description']
                    ))
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل البحث {e}")

    def get_trainer_id(self):
        name = self.var_trainer_name.get()
        return self.trainers_map.get(name)

    def add_course(self):
        name = self.var_name.get().strip()
        trainer_id = self.get_trainer_id()
        
        if not name:
            messagebox.showwarning("تنبيه", "اسم الدورة حقل إلزامي")
            return

        # التحقق من صحة المدرب إذا تم إدخال اسم
        if self.var_trainer_name.get() and not trainer_id:
             messagebox.showerror("خطأ", "المدرب المدخل غير موجود في النظام. يرجى اختيار مدرب من القائمة أو إضافته في قسم المدربين أولاً.")
             return

        try:
            with MySQLManager() as db:
                query = """
                    INSERT INTO courses (course_name, description, start_date, end_date, price, capacity, status, trainer_id, gender_limit)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                params = (
                    name, self.txt_desc.get("1.0", tk.END).strip(),
                    self.cal_start_date.get_date(), self.cal_end_date.get_date(),
                    self.var_price.get(),
                    self.var_capacity.get(), self.var_status.get(), trainer_id,
                    self.var_gender_limit.get()
                )
                db.execute_update(query, params)
                
            messagebox.showinfo("نجاح", "تم إضافة الدورة بنجاح")
            self.clear_form()
            self.load_courses()
        except Exception as e:
            messagebox.showerror("خطأ", f":حدث خطأ {e}")

    def update_course(self):
        course_id = self.var_id.get()
        if not course_id:
            messagebox.showwarning("تنبيه", "يرجى تحديد دورة للتعديل")
            return

        try:
            trainer_id = self.get_trainer_id()
            
            # التحقق من صحة المدرب إذا تم إدخال اسم
            if self.var_trainer_name.get() and not trainer_id:
                messagebox.showerror("خطأ", "المدرب المدخل غير موجود في النظام. يرجى اختيار مدرب من القائمة أو إضافته في قسم المدربين أولاً.")
                return

            with MySQLManager() as db:
                query = """
                    UPDATE courses 
                    SET course_name=%s, description=%s, start_date=%s, end_date=%s, 
                        price=%s, capacity=%s, status=%s, trainer_id=%s, gender_limit=%s
                    WHERE id=%s
                """
                params = (
                    self.var_name.get(), self.txt_desc.get("1.0", tk.END).strip(),
                    self.cal_start_date.get_date(), self.cal_end_date.get_date(),
                    self.var_price.get(),
                    self.var_capacity.get(), self.var_status.get(), trainer_id,
                    self.var_gender_limit.get(),
                    course_id
                )
                db.execute_update(query, params)
                
            messagebox.showinfo("نجاح", "تم تحديث بيانات الدورة")
            self.clear_form()
            self.load_courses()
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل التحديث {e}")

    def delete_course(self):
        course_id = self.var_id.get()
        if not course_id:
            messagebox.showwarning("تنبيه", "يرجى تحديد دورة للحذف")
            return

        if messagebox.askyesno("تأكيد", "هل أنت متأكد من حذف هذه الدورة؟"):
            try:
                with MySQLManager() as db:
                    db.execute_update("DELETE FROM courses WHERE id = %s", (course_id,))
                
                messagebox.showinfo("نجاح", "تم حذف الدورة")
                self.clear_form()
                self.load_courses()
            except Exception as e:
                messagebox.showerror("خطأ", f":فشل الحذف {e}")

    def on_tree_select(self, event):
        selected_item = self.tree.selection()
        if selected_item:
            values = self.tree.item(selected_item)['values']
            # values: (gender, status, capacity, price, end, start, trainer, name, id, description)
            
            self.var_id.set(values[8])
            self.var_name.set(values[7])
            self.var_trainer_name.set(values[6])
            self.var_start_date.set(values[5])
            if values[5]:
                self.cal_start_date.set_date(values[5])
            if values[4]:
                self.cal_end_date.set_date(values[4])
            self.var_price.set(values[3])
            self.var_capacity.set(values[2])
            self.var_status.set(values[1])
            self.var_gender_limit.set(values[0])
            
            # الوصف هو العنصر الأخير في values (رقم 9)
            self.txt_desc.delete("1.0", tk.END)
            if len(values) > 9:
                self.txt_desc.insert("1.0", values[9])

    def export_csv(self):
        try:
            file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
            if not file_path:
                return

            with MySQLManager() as db:
                query = """
                    SELECT c.*, t.name as trainer_name 
                    FROM courses c 
                    LEFT JOIN trainers t ON c.trainer_id = t.id 
                """
                courses = db.fetch_all(query)
            
            with open(file_path, mode='w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file)
                writer.writerow(["ID", "Course Name", "Trainer", "Start Date", "End Date", "Price", "Capacity", "Status", "Gender Limit", "Description"])
                for c in courses:
                    trainer = c['trainer_name'] if c['trainer_name'] else ""
                    writer.writerow([
                        c['id'], c['course_name'], trainer, 
                        c['start_date'], c['end_date'], c['price'], 
                        c['capacity'], c['status'], c.get('gender_limit', 'مختلطة'), c['description']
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
                required_columns = ["Course Name", "Price"]
                if not all(col in reader.fieldnames for col in required_columns):
                    messagebox.showerror("خطأ", "ملف CSV يجب أن يحتوي على الأعمدة: Course Name, Price")
                    return

                with MySQLManager() as db:
                    count = 0
                    for row in reader:
                        query = """
                            INSERT INTO courses (course_name, description, start_date, end_date, price, capacity, status, gender_limit)
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        """
                        # نفترض تواريخ افتراضية إذا لم تكن موجودة
                        s_date = row.get("Start Date") if row.get("Start Date") else None
                        e_date = row.get("End Date") if row.get("End Date") else None
                        
                        params = (
                            row.get("Course Name"), row.get("Description", ""), 
                            s_date, e_date, row.get("Price"),
                            row.get("Capacity", 20), row.get("Status", "open"),
                            row.get("Gender Limit", "مختلطة")
                        )
                        db.execute_update(query, params)
                        count += 1
            
            messagebox.showinfo("نجاح", f"تم استيراد {count} دورة بنجاح")
            self.load_courses()
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل الاستيراد {e}")

    def export_pdf_roster(self):
        course_id = self.var_id.get()
        course_name = self.var_name.get()
        
        if not course_id:
            messagebox.showwarning("تنبيه", "يرجى تحديد دورة أولاً")
            return

        try:
            file_path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")])
            if not file_path:
                return

            with MySQLManager() as db:
                # جلب الطلاب المسجلين في الدورة
                query = """
                    SELECT s.name, s.phone, s.email 
                    FROM enrollments e 
                    JOIN students s ON e.student_id = s.id 
                    WHERE e.course_id = %s
                """
                students = db.fetch_all(query, (course_id,))

            c = canvas.Canvas(file_path, pagesize=letter)
            width, height = letter
            
            # محاولة تسجيل خط عربي إذا وجد، وإلا استخدام الافتراضي
            # Arial هو الأكثر شيوعاً في ويندوز
            try:
                pdfmetrics.registerFont(TTFont('Arial', 'arial.ttf'))
                font_name = 'Arial'
            except:
                font_name = 'Helvetica' # لا يدعم العربية جيداً لكنه احتياطي

            c.setFont(font_name, 18)
            # العنوان
            title = f"Course Roster: {course_name}"
            c.drawCentredString(width / 2, height - 50, title)
            
            c.setFont(font_name, 12)
            c.drawString(50, height - 80, f"Date: {date.today()}")
            c.drawString(50, height - 100, "-" * 80)

            y = height - 130
            c.drawString(50, y, "Name")
            c.drawString(250, y, "Phone")
            c.drawString(400, y, "Email")
            y -= 20
            c.drawString(50, y, "-" * 80)
            y -= 20

            for s in students:
                c.drawString(50, y, str(s['name']))
                c.drawString(250, y, str(s['phone']))
                c.drawString(400, y, str(s['email']))
                y -= 20
                if y < 50:
                    c.showPage()
                    y = height - 50

            c.save()
            messagebox.showinfo("نجاح", "تم تصدير كشف الحضور (PDF) بنجاح")
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل تصدير PDF {e}")

    def clear_form(self):
        self.var_id.set("")
        self.var_name.set("")
        self.cal_start_date.set_date(date.today())
        self.cal_end_date.set_date(date.today())
        self.var_price.set(0.0)
        self.var_capacity.set(20)
        self.var_status.set("open")
        self.var_gender_limit.set("مختلطة")
        self.var_trainer_name.set("")
        self.txt_desc.delete("1.0", tk.END)
        if self.tree.selection():
            self.tree.selection_remove(*self.tree.selection())
