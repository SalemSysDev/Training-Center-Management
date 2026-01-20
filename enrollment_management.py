import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
from mysql_manager import MySQLManager

class EnrollmentManagementView:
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
        
        self.students_map = {}
        self.courses_map = {}
        self.courses_price_map = {}  # To store price for calculating remaining
        
        self.check_overdue_payments() # Check for overdue payments on load
        
        self.setup_ui()
        self.load_data_for_combos()
        self.load_enrollments()

    def check_overdue_payments(self):
        """Automatically cancel enrollments that are unpaid for more than 3 days"""
        try:
            with MySQLManager() as db:
                # Update status to 'ملغى' (Cancelled) for unpaid enrollments older than 3 days
                query = """
                    UPDATE enrollments 
                    SET status = 'ملغى' 
                    WHERE payment_status = 'غير مدفوع' 
                    AND status != 'ملغى' 
                    AND DATEDIFF(CURRENT_DATE, enrollment_date) > 3
                """
                db.execute_update(query)
        except Exception as e:
            print(f"Auto-cancellation check error: {e}")

    def setup_ui(self):
        # عنوان الصفحة
        header_frame = tk.Frame(self.parent, bg=self.colors["bg_main"])
        header_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(
            header_frame,
            text="إدارة التسجيل والاشتراكات",
            font=("Segoe UI", 20, "bold"),
            bg=self.colors["bg_main"],
            fg=self.colors["text_dark"]
        ).pack(side="right")

        # --- شريط البحث ---
        search_frame = tk.Frame(header_frame, bg=self.colors["bg_main"])
        search_frame.pack(side="left", padx=10)
        
        self.var_search = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.var_search, width=30)
        search_entry.pack(side="left", padx=5)
        search_entry.bind('<KeyRelease>', self.search_enrollment)
        
        tk.Button(
            search_frame, text="بحث (اسم المتدرب)", bg=self.colors["accent"], fg="white", 
            command=self.search_enrollment
        ).pack(side="left")
        
        tk.Button(
            search_frame, text="مسح الفلترة", bg="#e67e22", fg="white", 
            command=self.clear_filter
        ).pack(side="left", padx=5)

        tk.Button(
            search_frame, text="تحديث القوائم", bg="#95a5a6", fg="white", 
            command=self.refresh_all
        ).pack(side="left", padx=5)

        tk.Button(
            search_frame, text="تصدير CSV", bg="#27ae60", fg="white", 
            command=self.export_csv
        ).pack(side="left", padx=5)

        # checkbutton لعرض السجلات الملغاة/المنسحبة
        self.var_show_archive = tk.BooleanVar(value=False)
        tk.Checkbutton(
            search_frame, text="عرض السجلات الملغاة/المنسحبة", 
            variable=self.var_show_archive, 
            bg=self.colors["bg_main"], 
            command=self.load_enrollments
        ).pack(side="left", padx=10)

        # --- إطار النموذج (Form Frame) ---
        self.form_frame = tk.Frame(self.parent, bg=self.colors["white"], bd=1, relief="solid")
        self.form_frame.pack(fill="x", pady=(0, 20), ipady=10)

        # متغيرات الحقول
        self.var_id = tk.StringVar()
        self.var_student_name = tk.StringVar()
        self.var_course_name = tk.StringVar()
        self.var_status = tk.StringVar(value="نشط")
        self.var_payment = tk.StringVar(value="غير مدفوع")
        self.var_paid_amount = tk.DoubleVar(value=0.0)

        # تخطيط النموذج
        # الصف 1: الطالب، الدورة
        tk.Label(self.form_frame, text=": المتدرب", bg="white", font=("Segoe UI", 10, "bold")).grid(row=0, column=5, padx=5, pady=10, sticky="e")
        self.combo_student = ttk.Combobox(self.form_frame, textvariable=self.var_student_name, width=30)
        self.combo_student.grid(row=0, column=4, padx=5, pady=10)
        self.combo_student.bind('<KeyRelease>', self.filter_students)

        tk.Label(self.form_frame, text=": الدورة", bg="white", font=("Segoe UI", 10, "bold")).grid(row=0, column=3, padx=5, pady=10, sticky="e")
        self.combo_course = ttk.Combobox(self.form_frame, textvariable=self.var_course_name, width=30)
        self.combo_course.grid(row=0, column=2, padx=5, pady=10)
        self.combo_course.bind('<KeyRelease>', self.filter_courses)
        self.combo_course.bind("<<ComboboxSelected>>", self.on_course_selected)

        # عرض السعة
        self.lbl_capacity = tk.Label(self.form_frame, text="", bg="white", font=("Segoe UI", 9, "bold"), fg=self.colors["accent"])
        self.lbl_capacity.grid(row=0, column=1, padx=5, pady=10, sticky="w")

        # الصف 2: الحالة، الدفع، المبلغ المدفوع
        tk.Label(self.form_frame, text=": حالة التسجيل", bg="white", font=("Segoe UI", 10, "bold")).grid(row=1, column=5, padx=5, pady=10, sticky="e")
        ttk.Combobox(self.form_frame, textvariable=self.var_status, values=["نشط", "مكتمل", "ملغى", "منسحب"], state="readonly", width=28).grid(row=1, column=4, padx=5, pady=10)

        tk.Label(self.form_frame, text=": حالة الدفع", bg="white", font=("Segoe UI", 10, "bold")).grid(row=1, column=3, padx=5, pady=10, sticky="e")
        self.combo_payment = ttk.Combobox(self.form_frame, textvariable=self.var_payment, values=["مدفوع", "غير مدفوع", "جزئي"], state="readonly", width=28)
        self.combo_payment.grid(row=1, column=2, padx=5, pady=10)
        self.combo_payment.bind("<<ComboboxSelected>>", self.recalc_remaining)

        tk.Label(self.form_frame, text=": المبلغ المدفوع", bg="white", font=("Segoe UI", 10, "bold")).grid(row=2, column=5, padx=5, pady=10, sticky="e")
        self.entry_paid = ttk.Entry(self.form_frame, textvariable=self.var_paid_amount, width=30)
        self.entry_paid.grid(row=2, column=4, padx=5, pady=10)
        self.entry_paid.bind('<KeyRelease>', lambda e: self.recalc_remaining())

        self.lbl_remaining_balance = tk.Label(self.form_frame, text="المتبقي: 0.0", bg="white", font=("Segoe UI", 10, "bold"), fg=self.colors["danger"])
        self.lbl_remaining_balance.grid(row=2, column=2, padx=5, pady=10, sticky="e")

        # أزرار التحكم (الصف الذي يليه)
        btn_frame = tk.Frame(self.form_frame, bg="white")
        btn_frame.grid(row=4, column=0, columnspan=6, pady=15)

        self.btn_add = tk.Button(btn_frame, text="تسجيل متدرب", bg=self.colors["accent"], fg="white", font=("Segoe UI", 10, "bold"), padx=15, command=self.add_enrollment)
        self.btn_add.pack(side="right", padx=5)

        self.btn_update = tk.Button(btn_frame, text="تحديث الحالة", bg=self.colors["success"], fg="white", font=("Segoe UI", 10, "bold"), padx=15, command=self.update_enrollment)
        self.btn_update.pack(side="right", padx=5)
        
        self.btn_delete = tk.Button(btn_frame, text="إلغاء التسجيل", bg=self.colors["danger"], fg="white", font=("Segoe UI", 10, "bold"), padx=15, command=self.delete_enrollment)
        self.btn_delete.pack(side="right", padx=5)

        tk.Button(btn_frame, text="تفريغ الحقول", bg="#95a5a6", fg="white", font=("Segoe UI", 10), padx=10, command=self.clear_form).pack(side="right", padx=5)

        # --- قائمة التسجيلات (Treeview) ---
        tree_frame = tk.Frame(self.parent)
        tree_frame.pack(fill="both", expand=True)

        # ترتيب الأعمدة معكوس 
        columns = ("remaining", "paid", "payment_status", "status", "date", "course", "student", "id")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
        
        self.tree.heading("id", text="#")
        self.tree.heading("student", text="المتدرب")
        self.tree.heading("course", text="الدورة")
        self.tree.heading("date", text="تاريخ التسجيل")
        self.tree.heading("status", text="الحالة")
        self.tree.heading("payment_status", text="حالة الدفع")
        self.tree.heading("paid", text="المدفوع")
        self.tree.heading("remaining", text="المتبقي")

        self.tree.column("id", width=40, anchor="center")
        self.tree.column("student", width=150, anchor="e")
        self.tree.column("course", width=150, anchor="e")
        self.tree.column("date", width=100, anchor="center")
        self.tree.column("status", width=80, anchor="center")
        self.tree.column("payment_status", width=80, anchor="center")
        self.tree.column("paid", width=80, anchor="center")
        self.tree.column("remaining", width=80, anchor="center")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def on_course_selected(self, event=None):
        self.update_capacity_display()
        self.recalc_remaining()

    def filter_students(self, event):
        if event.keysym in ['Up', 'Down', 'Left', 'Right', 'Return', 'BackSpace', 'Escape']:
            return
        typed = self.var_student_name.get()
        if typed == '':
            data = list(self.students_map.keys())
        else:
            data = [item for item in self.students_map.keys() if typed.lower() in item.lower()]
        self.combo_student['values'] = data

    def filter_courses(self, event):
        if event.keysym in ['Up', 'Down', 'Left', 'Right', 'Return', 'BackSpace', 'Escape']:
            return
        typed = self.var_course_name.get()
        if typed == '':
            data = list(self.courses_map.keys())
        else:
            data = [item for item in self.courses_map.keys() if typed.lower() in item.lower()]
        self.combo_course['values'] = data

    def update_capacity_display(self, event=None):
        course_name = self.var_course_name.get()
        course_id = self.courses_map.get(course_name)
        
        if not course_id:
            if hasattr(self, 'lbl_capacity'):
                self.lbl_capacity.config(text="")
            return

        try:
            with MySQLManager() as db:
                # جلب السعة الكلية
                course_info = db.fetch_one("SELECT capacity FROM courses WHERE id = %s", (course_id,))
                capacity = course_info['capacity'] if course_info else 0
                
                # جلب عدد المسجلين (active only) - EXCLUDING cancelled and withdrawn
                # تم تعديل الاستعلام ليستثني الحالات 'ملغى' و 'منسحب'
                count_info = db.fetch_one(
                    "SELECT COUNT(*) as cnt FROM enrollments WHERE course_id = %s AND status NOT IN ('ملغى', 'منسحب')", 
                    (course_id,)
                )
                enrolled_count = count_info['cnt'] if count_info else 0
                
                remaining = capacity - enrolled_count
                
                text = f"المسجلين: {enrolled_count} / {capacity} (باقي: {remaining})"
                color = self.colors["success"] if remaining > 0 else self.colors["danger"]
                
                self.lbl_capacity.config(text=text, fg=color)
        except Exception as e:
            print(f"Error updating capacity: {e}")

    def recalc_remaining(self, event=None):
        course_name = self.var_course_name.get()
        course_id = self.courses_map.get(course_name)
        try:
            paid = float(self.var_paid_amount.get())
        except ValueError:
            paid = 0.0

        if course_id:
             price = self.courses_price_map.get(course_id, 0.0)
             remaining = max(0.0, price - paid)
             self.lbl_remaining_balance.config(text=f"المتبقي: {remaining:g}") # g format removes trailing zeros
        else:
             self.lbl_remaining_balance.config(text="المتبقي: -")


    def refresh_all(self):
        self.load_data_for_combos()
        self.load_enrollments()
        self.update_capacity_display()

    def clear_filter(self):
        self.var_search.set("")
        self.load_enrollments()

    def load_data_for_combos(self):
        try:
            with MySQLManager() as db:
                # تحميل الطلاب
                students = db.fetch_all("SELECT id, name FROM students ORDER BY name")
                self.students_map = {s['name']: s['id'] for s in students}
                self.combo_student['values'] = list(self.students_map.keys())

                # تحميل الدورات (المفتوحة فقط أو الكل حسب الرغبة، هنا سنعرض الكل ما عدا المنتهية)
                courses = db.fetch_all("SELECT id, course_name, price FROM courses WHERE status NOT IN ('finished', 'منتهية') ORDER BY course_name")
                self.courses_map = {c['course_name']: c['id'] for c in courses}
                self.courses_price_map = {c['id']: float(c['price']) for c in courses}
                self.combo_course['values'] = list(self.courses_map.keys())
        except Exception as e:
            print(f"Error loading combo data: {e}")

    def load_enrollments(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            with MySQLManager() as db:
                # شرط العرض بناء على الـ checkbox
                if self.var_show_archive.get():
                     # عرض الكل (بما في ذلك الملغى والمنسحب)
                     where_clause = ""
                else:
                     # إخفاء الملغى والمنسحب
                     where_clause = "WHERE e.status NOT IN ('ملغى', 'منسحب')"

                query = f"""
                    SELECT e.id, s.name as student_name, c.course_name, c.price as course_price,
                           e.enrollment_date, e.status, e.payment_status, e.paid_amount
                    FROM enrollments e
                    JOIN students s ON e.student_id = s.id
                    JOIN courses c ON e.course_id = c.id
                    {where_clause}
                    ORDER BY e.enrollment_date DESC, e.id DESC
                """
                enrollments = db.fetch_all(query)
                for e in enrollments:
                    price = float(e['course_price']) if e['course_price'] else 0.0
                    paid = float(e['paid_amount']) if e['paid_amount'] else 0.0
                    remaining = max(0.0, price - paid)
                    
                    self.tree.insert("", "end", values=(
                        remaining, paid, e['payment_status'], e['status'], e['enrollment_date'], 
                        e['course_name'], e['student_name'], e['id']
                    ))
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل تحميل البيانات {e}")

    def search_enrollment(self, event=None):
        keyword = self.var_search.get().strip()
        if not keyword:
            self.load_enrollments()
            return

        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            with MySQLManager() as db:
                base_query = """
                    SELECT e.id, s.name as student_name, c.course_name, c.price as course_price,
                           e.enrollment_date, e.status, e.payment_status, e.paid_amount
                    FROM enrollments e
                    JOIN students s ON e.student_id = s.id
                    JOIN courses c ON e.course_id = c.id
                    WHERE s.name LIKE %s
                """
                
                if not self.var_show_archive.get():
                     base_query += " AND e.status NOT IN ('ملغى', 'منسحب')"
                     
                base_query += " ORDER BY e.enrollment_date DESC"
                
                param = f"%{keyword}%"
                enrollments = db.fetch_all(base_query, (param,))
                for e in enrollments:
                    price = float(e['course_price']) if e['course_price'] else 0.0
                    paid = float(e['paid_amount']) if e['paid_amount'] else 0.0
                    remaining = max(0.0, price - paid)
                    
                    self.tree.insert("", "end", values=(
                        remaining, paid, e['payment_status'], e['status'], e['enrollment_date'], 
                        e['course_name'], e['student_name'], e['id']
                    ))
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل البحث {e}")

    def add_enrollment(self):
        student_name = self.var_student_name.get()
        course_name = self.var_course_name.get()
        
        if not student_name or not course_name:
            messagebox.showwarning("تنبيه", "يجب اختيار الطالب والدورة")
            return

        student_id = self.students_map.get(student_name)
        course_id = self.courses_map.get(course_name)

        if not student_id:
            messagebox.showerror("خطأ", "الطالب المختار غير موجود في النظام")
            return
        if not course_id:
            messagebox.showerror("خطأ", "الدورة المختارة غير موجودة في النظام")
            return

        try:
            with MySQLManager() as db:
                # 1. التحقق من سعة الدورة و الجنس
                course_info = db.fetch_one(
                    "SELECT capacity, course_name, gender_limit FROM courses WHERE id=%s", 
                    (course_id,)
                )
                if course_info:
                    capacity = course_info['capacity']
                    c_name = course_info['course_name']
                    # gender_limit might not exist if update_schema wasn't run, but we assume it was.
                    gender_limit = course_info.get('gender_limit', 'مختلط')

                    # 1.1 Check Gender Limit
                    student_info = db.fetch_one("SELECT gender FROM students WHERE id=%s", (student_id,))
                    student_gender = student_info['gender'] if student_info else 'غير محدد'
                    
                    if gender_limit != 'مختلط':
                        # تعريب للمقارنة
                        if (gender_limit == 'ذكور' and student_gender != 'ذكر') or \
                           (gender_limit == 'إناث' and student_gender != 'أنثى'):
                            messagebox.showerror("خطأ", f"الدورة مخصصة لـ {gender_limit} فقط، وجنس الطالب: {student_gender}")
                            return
                    
                    # 1.2 Check Capacity
                    count_result = db.fetch_one(
                        "SELECT COUNT(*) as count FROM enrollments WHERE course_id=%s AND status != 'ملغى' AND status != 'منسحب'", 
                        (course_id,)
                    )
                    current_enrolled = count_result['count'] if count_result else 0
                    
                    if current_enrolled >= capacity:
                        messagebox.showerror("الدورة ممتلئة", f"عذراً، الدورة التدريبية '{c_name}' مكتملة العدد.\nالسعة القصوى: {capacity}\nالمسجلين حالياً: {current_enrolled}")
                        return

                # 2. التحقق من عدم التكرار
                check = db.fetch_one(
                    "SELECT id FROM enrollments WHERE student_id=%s AND course_id=%s AND status != 'ملغى'", 
                    (student_id, course_id)
                )
                if check:
                    messagebox.showerror("خطأ", "هذا الطالب مسجل بالفعل في هذه الدورة")
                    return

                # جلب المبلغ المدفوع
                try:
                    paid_amt = float(self.var_paid_amount.get())
                except ValueError:
                    paid_amt = 0.0

                query = """
                    INSERT INTO enrollments (student_id, course_id, status, payment_status, paid_amount, enrollment_date)
                    VALUES (%s, %s, %s, %s, %s, CURRENT_DATE)
                """
                params = (
                    student_id, course_id, 
                    self.var_status.get(), self.var_payment.get(), paid_amt
                )
                db.execute_update(query, params)
                
            messagebox.showinfo("نجاح", "تم تسجيل الطالب بنجاح")
            self.update_capacity_display()
            self.clear_form()
            self.load_enrollments()
        except Exception as e:
            messagebox.showerror("خطأ", f":حدث خطأ {e}")

    def update_enrollment(self):
        enrollment_id = self.var_id.get()
        if not enrollment_id:
            messagebox.showwarning("تنبيه", "يرجى تحديد سجل للتعديل")
            return

        try:
            paid_amt = float(self.var_paid_amount.get())
        except ValueError:
            paid_amt = 0.0

        try:
            with MySQLManager() as db:
                query = """
                    UPDATE enrollments 
                    SET status=%s, payment_status=%s, paid_amount=%s
                    WHERE id=%s
                """
                params = (
                    self.var_status.get(), self.var_payment.get(), paid_amt, 
                    enrollment_id
                )
                db.execute_update(query, params)
                
            messagebox.showinfo("نجاح", "تم تحديث حالة التسجيل")
            self.clear_form()
            self.load_enrollments()
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل التحديث {e}")

    def delete_enrollment(self):
        enrollment_id = self.var_id.get()
        if not enrollment_id:
            messagebox.showwarning("تنبيه", "يرجى تحديد سجل للحذف")
            return

        if messagebox.askyesno("تأكيد", "هل أنت متأكد من إلغاء هذا التسجيل؟"):
            try:
                with MySQLManager() as db:
                    db.execute_update("DELETE FROM enrollments WHERE id = %s", (enrollment_id,))
                
                messagebox.showinfo("نجاح", "تم حذف السجل")
                self.update_capacity_display()
                self.clear_form()
                self.load_enrollments()
            except Exception as e:
                messagebox.showerror("خطأ", f":فشل الحذف {e}")

    def on_tree_select(self, event):
        selected_item = self.tree.selection()
        if selected_item:
            values = self.tree.item(selected_item)['values']
            # values: (remaining, paid, payment_status, status, date, course, student, id)
            # index:   0          1     2               3       4     5       6        7
            
            self.var_id.set(values[7])
            self.var_student_name.set(values[6])
            self.var_course_name.set(values[5])
            self.var_status.set(values[3])
            self.var_payment.set(values[2])
            
            try:
                self.var_paid_amount.set(float(values[1]))
            except ValueError:
                self.var_paid_amount.set(0.0)

            self.update_capacity_display()
            self.recalc_remaining()

    def clear_form(self):
        self.var_id.set("")
        self.var_student_name.set("")
        self.var_course_name.set("")
        self.var_status.set("نشط")
        self.var_payment.set("غير مدفوع")
        self.var_paid_amount.set(0.0)
        self.lbl_remaining_balance.config(text="المتبقي: -")
        
        if hasattr(self, 'lbl_capacity'):
            self.lbl_capacity.config(text="")
            
        if self.tree.selection():
            self.tree.selection_remove(*self.tree.selection())

    def export_csv(self):
        try:
            file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
            if not file_path:
                return

            with MySQLManager() as db:
                query = """
                    SELECT e.id, s.name as student_name, c.course_name, c.price as course_price,
                           e.enrollment_date, e.status, e.payment_status, e.paid_amount
                    FROM enrollments e
                    JOIN students s ON e.student_id = s.id
                    JOIN courses c ON e.course_id = c.id
                """
                enrollments = db.fetch_all(query)
            
            with open(file_path, mode='w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file)
                writer.writerow(["ID", "Student Name", "Course Name", "Enrollment Date", "Status", "Payment Status", "Paid Amount", "Remaining"])
                for e in enrollments:
                    price = float(e['course_price']) if e['course_price'] else 0.0
                    paid = float(e['paid_amount']) if e['paid_amount'] else 0.0
                    remaining = max(0.0, price - paid)
                    
                    writer.writerow([
                        e['id'], e['student_name'], e['course_name'], 
                        e['enrollment_date'], e['status'], e['payment_status'],
                        paid, remaining
                    ])
            
            messagebox.showinfo("نجاح", "تم تصدير البيانات بنجاح")
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل التصدير {e}")
