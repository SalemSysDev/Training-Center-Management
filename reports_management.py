import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
from reportlab.lib.pagesizes import letter, landscape
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from mysql_manager import MySQLManager
from datetime import date
import arabic_reshaper
from bidi.algorithm import get_display

class ReportsView:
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

    def _get_ar_text(self, text):
        try:
            reshaped_text = arabic_reshaper.reshape(str(text))
            bidi_text = get_display(reshaped_text)
            return bidi_text
        except:
            return str(text)

    def setup_ui(self):
        # عنوان الصفحة
        header_frame = tk.Frame(self.parent, bg=self.colors["bg_main"])
        header_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(
            header_frame,
            text="التقارير والإحصائيات",
            font=("Segoe UI", 20, "bold"),
            bg=self.colors["bg_main"],
            fg=self.colors["text_dark"]
        ).pack(side="right")

        # --- نظام التبويبات (Tabs) ---
        self.notebook = ttk.Notebook(self.parent)
        self.notebook.pack(fill="both", expand=True)

        # تبويب 1: التقرير المالي
        self.tab_financial = tk.Frame(self.notebook, bg=self.colors["bg_main"])
        self.notebook.add(self.tab_financial, text="   التقرير المالي   ")
        self.setup_financial_tab()

        # تبويب 2: تقرير الحضور
        self.tab_attendance = tk.Frame(self.notebook, bg=self.colors["bg_main"])
        self.notebook.add(self.tab_attendance, text="   تقرير الحضور والغياب   ")
        self.setup_attendance_tab()

        # تبويب 3: المتفوقين
        self.tab_top = tk.Frame(self.notebook, bg=self.colors["bg_main"])
        self.notebook.add(self.tab_top, text="   أوائل الطلاب   ")
        self.setup_top_students_tab()

        # تبويب 4: الشهادات
        self.tab_certificates = tk.Frame(self.notebook, bg=self.colors["bg_main"])
        self.notebook.add(self.tab_certificates, text="   إصدار الشهادات   ")
        self.setup_certificates_tab()

    # ---------------------------------------------------------
    # التقرير المالي
    # ---------------------------------------------------------
    def setup_financial_tab(self):
        # شريط التحكم
        control_frame = tk.Frame(self.tab_financial, bg=self.colors["white"], bd=1, relief="solid")
        control_frame.pack(fill="x", pady=10, padx=10, ipady=5)
        
        # أزرار (تم تعديل الترتيب)
        tk.Button(
            control_frame, text="تحديث التقرير", bg=self.colors["accent"], fg="white",
            command=self.load_financial_report
        ).pack(side="right", padx=10)

        tk.Button(
            control_frame, text="تصدير PDF", bg="#e74c3c", fg="white",
            command=self.export_financial_pdf
        ).pack(side="right", padx=5)

        tk.Button(
            control_frame, text="تصدير CSV", bg="#27ae60", fg="white",
            command=self.export_financial_csv
        ).pack(side="right", padx=5)

        # --- فلترة ---
        filter_frame = tk.Frame(control_frame, bg="white")
        filter_frame.pack(side="right", padx=10)
        
        tk.Label(filter_frame, text=": حالة الدفع", bg="white").pack(side="right", padx=5)
        self.var_fin_filter = tk.StringVar(value="الكل")
        cb_filter = ttk.Combobox(filter_frame, textvariable=self.var_fin_filter, values=["الكل", "مدفوع", "غير مدفوع", "جزئي"], state="readonly", width=12)
        cb_filter.pack(side="right")
        cb_filter.bind("<<ComboboxSelected>>", lambda e: self.load_financial_report())

        # ملخص سريع
        stats_frame = tk.Frame(control_frame, bg="white")
        stats_frame.pack(side="left", padx=10)

        tk.Label(stats_frame, text=": المتوقع", bg="white", font=("Segoe UI", 10)).pack(side="left", padx=2)
        self.lbl_total_expected = tk.Label(stats_frame, text="0", bg="white", font=("Segoe UI", 10, "bold"), fg="#2980b9")
        self.lbl_total_expected.pack(side="left", padx=5)

        tk.Label(stats_frame, text="|", bg="white", font=("Segoe UI", 10), fg="#bdc3c7").pack(side="left", padx=5)

        tk.Label(stats_frame, text=": المحصل", bg="white", font=("Segoe UI", 10)).pack(side="left", padx=2)
        self.lbl_total_collected = tk.Label(stats_frame, text="0", bg="white", font=("Segoe UI", 10, "bold"), fg="#27ae60")
        self.lbl_total_collected.pack(side="left", padx=5)

        tk.Label(stats_frame, text="|", bg="white", font=("Segoe UI", 10), fg="#bdc3c7").pack(side="left", padx=5)

        tk.Label(stats_frame, text=": الديون", bg="white", font=("Segoe UI", 10)).pack(side="left", padx=2)
        self.lbl_total_remaining = tk.Label(stats_frame, text="0", bg="white", font=("Segoe UI", 10, "bold"), fg="#c0392b")
        self.lbl_total_remaining.pack(side="left", padx=5)

        # الجدول
        tree_frame = tk.Frame(self.tab_financial)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Columns
        columns = ("remaining", "paid", "price", "payment_status", "date", "student", "course")
        self.tree_fin = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
        
        self.tree_fin.heading("date", text="تاريخ التسجيل")
        self.tree_fin.heading("payment_status", text="حالة الدفع")
        self.tree_fin.heading("price", text="السعر")
        self.tree_fin.heading("paid", text="المدفوع")
        self.tree_fin.heading("remaining", text="المتبقي")
        self.tree_fin.heading("student", text="المتدرب")
        self.tree_fin.heading("course", text="الدورة")

        self.tree_fin.column("date", width=100, anchor="center")
        self.tree_fin.column("payment_status", width=90, anchor="center")
        self.tree_fin.column("price", width=80, anchor="center")
        self.tree_fin.column("paid", width=80, anchor="center")
        self.tree_fin.column("remaining", width=80, anchor="center")
        self.tree_fin.column("student", width=150, anchor="e")
        self.tree_fin.column("course", width=150, anchor="e")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree_fin.yview)
        self.tree_fin.configure(yscroll=scrollbar.set)
        
        self.tree_fin.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # تحميل البيانات الأولية
        self.load_financial_report()

    def load_financial_report(self):
        for item in self.tree_fin.get_children():
            self.tree_fin.delete(item)
            
        try:
            with MySQLManager() as db:
                base_query = """
                    SELECT c.course_name, s.name, c.price, e.payment_status, e.enrollment_date, e.paid_amount
                    FROM enrollments e
                    JOIN courses c ON e.course_id = c.id
                    JOIN students s ON e.student_id = s.id
                """
                params = []
                
                # تطبيق الفلترة
                if hasattr(self, 'var_fin_filter'):
                    filter_val = self.var_fin_filter.get()
                    if filter_val != "الكل":
                        base_query += " WHERE e.payment_status = %s "
                        params.append(filter_val)
                
                base_query += " ORDER BY e.enrollment_date DESC"
                
                rows = db.fetch_all(base_query, tuple(params))
                
                total_expected = 0.0
                total_collected = 0.0
                total_remaining = 0.0
                
                for r in rows:
                    price = float(r['price']) if r['price'] else 0.0
                    paid = float(r['paid_amount']) if r['paid_amount'] else 0.0
                    remaining = max(0.0, price - paid)
                    
                    total_expected += price
                    total_collected += paid
                    total_remaining += remaining
                        
                    self.tree_fin.insert("", "end", values=(
                        f"{remaining:.2f}", f"{paid:.2f}", f"{price:.2f}", 
                        r['payment_status'], r['enrollment_date'], 
                        r['name'], r['course_name']
                    ))
                
                self.lbl_total_expected.config(text=f"{total_expected:,.0f}")
                self.lbl_total_collected.config(text=f"{total_collected:,.0f}")
                self.lbl_total_remaining.config(text=f"{total_remaining:,.0f}")
                
        except Exception as e:
            print(f"Error loading financial report: {e}")

    def export_financial_csv(self):
        try:
            file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
            if not file_path:
                return

            with MySQLManager() as db:
                query = """
                    SELECT c.course_name, s.name, c.price, e.payment_status, e.enrollment_date, e.paid_amount
                    FROM enrollments e
                    JOIN courses c ON e.course_id = c.id
                    JOIN students s ON e.student_id = s.id
                """
                rows = db.fetch_all(query)
            
            with open(file_path, mode='w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file)
                writer.writerow(["Course", "Student", "Price", "Paid", "Remaining", "Payment Status", "Date"])
                for r in rows:
                    price = float(r['price']) if r['price'] else 0.0
                    paid = float(r['paid_amount']) if r['paid_amount'] else 0.0
                    remaining = max(0.0, price - paid)
                    
                    writer.writerow([
                        r['course_name'], r['name'], price, paid, remaining,
                        r['payment_status'], r['enrollment_date']
                    ])
            
            messagebox.showinfo("نجاح", "تم تصدير التقرير المالي (CSV) بنجاح")
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل التصدير {e}")

    def export_financial_pdf(self):
        try:
            file_path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")])
            if not file_path:
                return

            with MySQLManager() as db:
                query = """
                    SELECT c.course_name, s.name, c.price, e.payment_status, e.enrollment_date, e.paid_amount
                    FROM enrollments e
                    JOIN courses c ON e.course_id = c.id
                    JOIN students s ON e.student_id = s.id
                """
                rows = db.fetch_all(query)

            c = canvas.Canvas(file_path, pagesize=letter)
            width, height = letter
            
            try:
                # محاولة تحميل خط يدعم العربية (Arial)
                pdfmetrics.registerFont(TTFont('Arial', 'arial.ttf'))
                font_name = 'Arial'
            except:
                font_name = 'Helvetica' # fallback (لن يدعم العربية)

            c.setFont(font_name, 18)
            # العنوان
            c.drawCentredString(width / 2, height - 50, self._get_ar_text("التقرير المالي"))
            
            c.setFont(font_name, 12)
            c.drawRightString(width - 50, height - 80, f"Date: {date.today()}")
            c.line(30, height - 100, width - 30, height - 100)

            y = height - 130
            # Headers - Right Aligned for Arabic
            c.drawRightString(550, y, self._get_ar_text("الدورة"))
            c.drawRightString(400, y, self._get_ar_text("الطالب"))
            c.drawRightString(300, y, self._get_ar_text("السعر"))
            c.drawRightString(220, y, self._get_ar_text("المدفوع"))
            c.drawRightString(140, y, self._get_ar_text("المتبقي"))
            c.drawRightString(80, y, self._get_ar_text("الحالة"))
            
            y -= 20
            c.line(30, y, width - 30, y)
            y -= 25

            total_collected = 0
            for r in rows:
                price = float(r['price']) if r['price'] else 0.0
                paid = float(r['paid_amount']) if r['paid_amount'] else 0.0
                diff = max(0.0, price - paid)
                total_collected += paid
                
                c.drawRightString(550, y, self._get_ar_text(str(r['course_name'])[:30]))
                c.drawRightString(400, y, self._get_ar_text(str(r['name'])[:25]))
                c.drawRightString(300, y, f"{price:.0f}")
                c.drawRightString(220, y, f"{paid:.0f}")
                c.drawRightString(140, y, f"{diff:.0f}")
                c.drawRightString(80, y, self._get_ar_text(str(r['payment_status'])))
                
                y -= 20
                if y < 50:
                    c.showPage()
                    c.setFont(font_name, 12)
                    y = height - 50
            
            c.line(30, y, width - 30, y)
            c.setFont(font_name, 14)
            c.drawRightString(width - 50, y - 40, self._get_ar_text(f"إجمالي المحصل: {total_collected:,.2f}"))

            c.save()
            messagebox.showinfo("نجاح", "تم تصدير التقرير المالي (PDF) بنجاح")
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل تصدير PDF {e}")

    # ---------------------------------------------------------
    # تقرير الحضور
    # ---------------------------------------------------------
    def setup_attendance_tab(self):
        # شريط التحكم
        control_frame = tk.Frame(self.tab_attendance, bg=self.colors["white"], bd=1, relief="solid")
        control_frame.pack(fill="x", pady=10, padx=10, ipady=5)
        
        # أزرار (اليسار)
        tk.Button(
            control_frame, text="عرض التقرير", bg=self.colors["accent"], fg="white",
            command=self.load_attendance_report
        ).pack(side="left", padx=20)

        tk.Button(
            control_frame, text="تصدير CSV", bg="#27ae60", fg="white",
            command=self.export_attendance_csv
        ).pack(side="left", padx=5)

        tk.Button(
            control_frame, text="PDF تصدير", bg="#e74c3c", fg="white",
            command=self.export_attendance_pdf
        ).pack(side="left", padx=5)

        # خيارات (اليمين)
        tk.Label(control_frame, text=": الدورة", bg="white").pack(side="right", padx=5)
        self.var_course_att = tk.StringVar()
        self.combo_course_att = ttk.Combobox(control_frame, textvariable=self.var_course_att, width=25)
        self.combo_course_att.pack(side="right", padx=5)
        self.combo_course_att.bind('<KeyRelease>', self.filter_courses)
        
        # فلتر نوع التقرير
        tk.Label(control_frame, text=": نوع التقرير", bg="white").pack(side="right", padx=5)
        self.var_att_type = tk.StringVar(value="شامل")
        ttk.Combobox(
            control_frame, textvariable=self.var_att_type, 
            values=["شامل", "غياب وتأخير فقط"], state="readonly", width=15
        ).pack(side="right", padx=5)

        # تحميل الدورات للكومبو
        self.load_courses_for_combo()

        # الجدول
        tree_frame = tk.Frame(self.tab_attendance)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("percentage", "late", "absent", "present", "total_sessions", "student")
        self.tree_att = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
        
        self.tree_att.heading("percentage", text="نسبة الحضور")
        self.tree_att.heading("late", text="تأخير")
        self.tree_att.heading("absent", text="غياب")
        self.tree_att.heading("present", text="حضور")
        self.tree_att.heading("total_sessions", text="إجمالي الجلسات")
        self.tree_att.heading("student", text="الطالب")

        self.tree_att.column("percentage", width=100, anchor="center")
        self.tree_att.column("late", width=80, anchor="center")
        self.tree_att.column("absent", width=80, anchor="center")
        self.tree_att.column("present", width=80, anchor="center")
        self.tree_att.column("total_sessions", width=100, anchor="center")
        self.tree_att.column("student", width=200, anchor="e")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree_att.yview)
        self.tree_att.configure(yscroll=scrollbar.set)
        
        self.tree_att.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # تفعيل النقر المزدوج لعرض التفاصيل
        self.tree_att.bind("<Double-1>", self.show_student_details)

    def load_courses_for_combo(self):
        try:
            with MySQLManager() as db:
                courses = db.fetch_all("SELECT course_name FROM courses ORDER BY course_name")
                self.all_courses = [c['course_name'] for c in courses]
                self.combo_course_att['values'] = self.all_courses
        except:
            self.all_courses = []

    def filter_courses(self, event):
        if event.keysym in ['Up', 'Down', 'Left', 'Right', 'Return', 'BackSpace', 'Escape']:
            return
        typed = self.var_course_att.get()
        if typed == '':
            self.combo_course_att['values'] = self.all_courses
        else:
            self.combo_course_att['values'] = [item for item in self.all_courses if typed.lower() in item.lower()]

    def load_attendance_report(self):
        course_name = self.var_course_att.get()
        if not course_name:
            messagebox.showwarning("تنبيه", "يرجى اختيار دورة")
            return

        report_type = self.var_att_type.get() # شامل أو غياب وتأخير فقط

        for item in self.tree_att.get_children():
            self.tree_att.delete(item)

        try:
            with MySQLManager() as db:
                # استعلام معقد قليلاً لحساب الإحصائيات
                course = db.fetch_one("SELECT id FROM courses WHERE course_name = %s", (course_name,))
                if not course:
                    return
                course_id = course['id']

                # جلب الطلاب المسجلين في الدورة (نشطين فقط لتجنب المنسحبين)
                enrollments = db.fetch_all("""
                    SELECT e.id as enrollment_id, s.name 
                    FROM enrollments e 
                    JOIN students s ON e.student_id = s.id 
                    WHERE e.course_id = %s AND e.status NOT IN ('ملغى', 'منسحب')
                    ORDER BY s.id ASC
                """, (course_id,))

                for enr in enrollments:
                    eid = enr['enrollment_id']
                    name = enr['name']
                    
                    # حساب الحضور
                    stats = db.fetch_all("SELECT status, COUNT(*) as count FROM attendance WHERE enrollment_id = %s GROUP BY status", (eid,))
                    
                    counts = {"present": 0, "absent": 0, "late": 0, "excused": 0}
                    total = 0
                    for s in stats:
                        status_key = s['status']
                        count = s['count']
                        if status_key in counts:
                            counts[status_key] = count
                        total += count
                    
                    # الفلترة (إذا اختار غياب وتأخير فقط، نتجاوز الطالب الملتزم تماماً؟)
                    # أو نعرض فقط من لديه غياب أو تأخير > 0
                    if report_type == "غياب وتأخير فقط":
                        if counts['absent'] == 0 and counts['late'] == 0:
                            continue

                    # حساب النسبة (نعتبر الحضور والمتأخر والمعذور كحضور نسبي، أو الحضور فقط)
                    present_calc = counts['present'] + counts['late']
                    percentage = (present_calc / total * 100) if total > 0 else 0.0
                    
                    self.tree_att.insert("", "end", iid=str(eid), values=(
                        f"{percentage:.1f}%", counts['late'], counts['absent'], counts['present'], total, name
                    ))

        except Exception as e:
            messagebox.showerror("خطأ", f":فشل تحميل التقرير {e}")

    def show_student_details(self, event):
        selected_item = self.tree_att.selection()
        if not selected_item:
            return
        
        enrollment_id = selected_item[0]
        
        item_values = self.tree_att.item(enrollment_id, 'values')
        student_name = item_values[5]
        
        top = tk.Toplevel(self.parent)
        top.title(f"سجل الحضور التفصيلي: {student_name}")
        top.geometry("600x400")
        
        columns = ("notes", "status", "date")
        tree = ttk.Treeview(top, columns=columns, show="headings")
        tree.heading("date", text="التاريخ")
        tree.heading("status", text="الحالة")
        tree.heading("notes", text="ملاحظات")
        
        tree.column("date", width=100, anchor="center")
        tree.column("status", width=100, anchor="center")
        tree.column("notes", width=300, anchor="e")
        
        tree.pack(fill="both", expand=True, padx=10, pady=10)
        
        try:
            with MySQLManager() as db:
                records = db.fetch_all(
                    "SELECT date, status, notes FROM attendance WHERE enrollment_id = %s ORDER BY date DESC", 
                    (enrollment_id,)
                )
                
                status_map = {
                    "present": "حضور",
                    "absent": "غياب",
                    "late": "تأخير",
                    "excused": "عذر"
                }
                
                for r in records:
                    status_text = status_map.get(r['status'], r['status'])
                    tree.insert("", "end", values=(r['notes'], status_text, r['date']))
                    
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل تحميل التفاصيل {e}")

    def export_attendance_csv(self):
        course_name = self.var_course_att.get()
        if not course_name:
            messagebox.showwarning("تنبيه", "يرجى اختيار دورة وعرض التقرير أولاً")
            return

        if not self.tree_att.get_children():
            messagebox.showwarning("تنبيه", "لا توجد بيانات لتصديرها")
            return

        try:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".csv", 
                filetypes=[("CSV files", "*.csv")],
                initialfile=f"Attendance_Report_{course_name}_{date.today()}.csv"
            )
            if not file_path:
                return

            with open(file_path, mode='w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file)
                writer.writerow(["Student", "Total Sessions", "Present", "Absent", "Late", "Attendance Percentage"])
                for item in self.tree_att.get_children():
                    values = self.tree_att.item(item)['values']
                    writer.writerow([
                        values[5], values[4], values[3], values[2], values[1], values[0]
                    ])
            
            messagebox.showinfo("نجاح", "تم تصدير تقرير الحضور (CSV) بنجاح")
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل التصدير {e}")

    # ---------------------------------------------------------
    # لوحة الشرف (أوائل الطلاب)
    # ---------------------------------------------------------
    def setup_top_students_tab(self):
        # شريط التحكم
        control_frame = tk.Frame(self.tab_top, bg=self.colors["white"], bd=1, relief="solid")
        control_frame.pack(fill="x", pady=10, padx=10, ipady=5)
        
        # قائمة الدورات
        tk.Label(control_frame, text=": الدورة", bg="white", font=("Segoe UI", 10, "bold")).pack(side="right", padx=5)
        self.var_course_top = tk.StringVar()
        self.combo_course_top = ttk.Combobox(control_frame, textvariable=self.var_course_top, width=30)
        self.combo_course_top.pack(side="right", padx=5)
        
        # زر العرض
        tk.Button(
            control_frame, text="عرض الأوائل", bg=self.colors["accent"], fg="white", font=("Segoe UI", 9, "bold"),
            command=self.load_top_students
        ).pack(side="right", padx=15)

        tk.Button(
            control_frame, text="PDF تصدير", bg="#e74c3c", fg="white", font=("Segoe UI", 9, "bold"),
            command=self.export_top_students_pdf
        ).pack(side="left", padx=5)

        tk.Button(
            control_frame, text="CSV تصدير", bg="#27ae60", fg="white", font=("Segoe UI", 9, "bold"),
            command=self.export_top_students_csv
        ).pack(side="left", padx=5)
        
        # تحميل الدورات عند الفتح
        self.combo_course_top.bind('<Button-1>', lambda e: self.reload_courses_top())

        # الجدول
        tree_frame = tk.Frame(self.tab_top)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # الأعمدة: الترتيب، الاسم، نسبة الحضور، الدرجة العملية، الدرجة النهائية
        columns = ("final_score", "practical_score", "att_score", "student", "rank")
        self.tree_top = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
        
        self.tree_top.heading("rank", text="الترتيب")
        self.tree_top.heading("student", text="الطالب")
        self.tree_top.heading("att_score", text="نسبة الحضور (%30)")
        self.tree_top.heading("practical_score", text="التقييم العملي (%70)")
        self.tree_top.heading("final_score", text="الدرجة النهائية")

        self.tree_top.column("rank", width=60, anchor="center")
        self.tree_top.column("student", width=200, anchor="e")
        self.tree_top.column("att_score", width=120, anchor="center")
        self.tree_top.column("practical_score", width=120, anchor="center")
        self.tree_top.column("final_score", width=120, anchor="center")

        self.tree_top.pack(fill="both", expand=True)
        
        # ملاحظة توضيحية
        tk.Label(self.tab_top, text="* يتم حساب الدرجة النهائية: (نسبة الحضور × 0.30) + (الدرجة العملية × 0.70)", 
                 bg=self.colors["bg_main"], fg="#7f8c8d").pack(pady=5)

    def reload_courses_top(self):
        try:
            with MySQLManager() as db:
                # عرض جميع الدورات بما فيها المنتهية لحساب الأوائل
                courses = db.fetch_all("SELECT course_name FROM courses ORDER BY course_name")
                vals = [c['course_name'] for c in courses]
                self.combo_course_top['values'] = vals
        except:
             pass

    def load_top_students(self):
        course_name = self.var_course_top.get()
        if not course_name:
            messagebox.showwarning("تنبيه", "يرجى اختيار دورة أولاً")
            return

        for item in self.tree_top.get_children():
            self.tree_top.delete(item)

        try:
            with MySQLManager() as db:
                course = db.fetch_one("SELECT id FROM courses WHERE course_name = %s", (course_name,))
                if not course:
                    return
                course_id = course['id']

                # جلب الطلاب
                enrollments = db.fetch_all("""
                    SELECT e.id as enrollment_id, s.name, e.practical_score
                    FROM enrollments e 
                    JOIN students s ON e.student_id = s.id 
                    WHERE e.course_id = %s AND e.status NOT IN ('ملغى', 'منسحب')
                """, (course_id,))

                calculated_list = []

                for enr in enrollments:
                    eid = enr['enrollment_id']
                    name = enr['name']
                    practical = float(enr['practical_score']) if enr['practical_score'] is not None else 0.0
                    
                    # حساب الحضور
                    stats = db.fetch_all("SELECT status, COUNT(*) as count FROM attendance WHERE enrollment_id = %s GROUP BY status", (eid,))
                    
                    present_count = 0
                    total_sessions = 0
                    
                    for s in stats:
                        count = s['count']
                        total_sessions += count
                        if s['status'] in ['present', 'late', 'excused']: 
                             present_count += count
                             
                    att_percentage = (present_count / total_sessions * 100) if total_sessions > 0 else 0.0
                    
                    final_score = (att_percentage * 0.30) + (practical * 0.70)
                    
                    calculated_list.append({
                        "name": name,
                        "att_pct": att_percentage,
                        "practical": practical,
                        "final": final_score
                    })
                
                # ترتيب تنازلي وأخذ أعلى 5
                calculated_list.sort(key=lambda x: x['final'], reverse=True)
                top_5 = calculated_list[:5]
                
                rank = 1
                for s in top_5:
                    self.tree_top.insert("", "end", values=(
                        f"{s['final']:.2f}",
                        f"{s['practical']:.2f}",
                        f"{s['att_pct']:.1f}%",
                        s['name'],
                        f"#{rank}"
                    ))
                    rank += 1
                    
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل حساب النتائج {e}")

    def export_attendance_pdf(self):
        try:
            file_path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")])
            if not file_path:
                return

            c = canvas.Canvas(file_path, pagesize=letter)
            width, height = letter
            
            try:
                pdfmetrics.registerFont(TTFont('Arial', 'arial.ttf'))
                font_name = 'Arial'
            except:
                font_name = 'Helvetica'

            c.setFont(font_name, 18)
            c.drawCentredString(width / 2, height - 50, self._get_ar_text("تقرير الحضور"))
            
            c.setFont(font_name, 12)
            c.drawRightString(width - 50, height - 80, f"Date: {date.today()}")
            
            course_name = self.var_course_att.get()
            if course_name:
                c.drawRightString(width - 50, height - 100, self._get_ar_text(f"الدورة: {course_name}"))
            
            c.line(30, height - 110, width - 30, height - 110)

            y = height - 140
            # Headers: Percentage, Late, Absent, Present, Sessions, Student
            c.drawRightString(550, y, self._get_ar_text("الطالب"))
            c.drawRightString(350, y, self._get_ar_text("الإجمالي"))
            c.drawRightString(300, y, self._get_ar_text("حضور"))
            c.drawRightString(250, y, self._get_ar_text("غياب"))
            c.drawRightString(200, y, self._get_ar_text("تأخير"))
            c.drawRightString(100, y, self._get_ar_text("النسبة"))
            
            y -= 25
            c.line(30, y+5, width - 30, y+5)

            # "percentage", "late", "absent", "present", "total_sessions", "student"
            # Values in tree: [0]=perc, [1]=late, [2]=absent, [3]=present, [4]=total, [5]=student
            for item in self.tree_att.get_children():
                values = self.tree_att.item(item)['values']
                
                c.drawRightString(550, y, self._get_ar_text(str(values[5])[:25]))
                c.drawRightString(350, y, str(values[4]))
                c.drawRightString(300, y, str(values[3]))
                c.drawRightString(250, y, str(values[2]))
                c.drawRightString(200, y, str(values[1]))
                c.drawRightString(100, y, str(values[0]))
                
                y -= 20
                if y < 50:
                    c.showPage()
                    c.setFont(font_name, 12)
                    y = height - 50
            
            c.save()
            messagebox.showinfo("نجاح", "تم تصدير تقرير الحضور (PDF) بنجاح")
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل تصدير PDF {e}")

    def export_top_students_csv(self):
        try:
            file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
            if not file_path:
                return

            with open(file_path, mode='w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file)
                # columns = ("final_score", "practical_score", "att_score", "student", "rank")
                header = ["الترتيب", "الطالب", "نسبة الحضور", "الدرجة العملية", "الدرجة النهائية"]
                writer.writerow(header)
                
                for item in self.tree_top.get_children():
                    values = self.tree_top.item(item)['values']
                    # tree order: final, pract, att, student, rank
                    # csv order: rank, student, att, pract, final
                    writer.writerow([
                        values[4], values[3], values[2], values[1], values[0]
                    ])
            
            messagebox.showinfo("نجاح", "تم تصدير قائمة الأوائل (CSV) بنجاح")
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل التصدير {e}")

    def export_top_students_pdf(self):
        try:
            file_path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")])
            if not file_path:
                return

            c = canvas.Canvas(file_path, pagesize=letter)
            width, height = letter
            
            try:
                pdfmetrics.registerFont(TTFont('Arial', 'arial.ttf'))
                font_name = 'Arial'
            except:
                font_name = 'Helvetica'

            c.setFont(font_name, 18)
            c.drawCentredString(width / 2, height - 50, self._get_ar_text("قائمة أوائل الطلاب"))
            
            course_name = self.var_course_top.get()
            if course_name:
                c.setFont(font_name, 14)
                c.drawCentredString(width / 2, height - 80, self._get_ar_text(f"الدورة: {course_name}"))
            
            c.line(30, height - 100, width - 30, height - 100)

            y = height - 130
            c.setFont(font_name, 12)
            # Rank, Student, Att, Pract, Final
            c.drawRightString(550, y, self._get_ar_text("الترتيب"))
            c.drawRightString(450, y, self._get_ar_text("الطالب"))
            c.drawRightString(300, y, self._get_ar_text("الحضور %"))
            c.drawRightString(200, y, self._get_ar_text("العملي"))
            c.drawRightString(100, y, self._get_ar_text("النهائية"))
            
            y -= 25
            c.line(30, y+5, width - 30, y+5)

            for item in self.tree_top.get_children():
                values = self.tree_top.item(item)['values']
                # tree values: final, pract, att, student, rank
                
                c.drawRightString(550, y, str(values[4]))
                c.drawRightString(450, y, self._get_ar_text(str(values[3])))
                c.drawRightString(300, y, str(values[2]))
                c.drawRightString(200, y, str(values[1]))
                c.drawRightString(100, y, str(values[0]))
                
                y -= 20
                if y < 50:
                    c.showPage()
                    c.setFont(font_name, 12)
                    y = height - 50
            
            c.save()
            messagebox.showinfo("نجاح", "تم تصدير قائمة الأوائل (PDF) بنجاح")
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل تصدير PDF {e}")

    # ---------------------------------------------------------
    # إصدار الشهادات
    # ---------------------------------------------------------
    def setup_certificates_tab(self):
        # شريط التحكم
        control_frame = tk.Frame(self.tab_certificates, bg=self.colors["white"], bd=1, relief="solid")
        control_frame.pack(fill="x", pady=10, padx=10, ipady=5)
        
        # القائمة المنسدلة للدورات
        tk.Label(control_frame, text=": الدورة", bg="white", font=("Segoe UI", 10, "bold")).pack(side="right", padx=5)
        self.var_course_cert = tk.StringVar()
        self.combo_course_cert = ttk.Combobox(control_frame, textvariable=self.var_course_cert, width=30)
        self.combo_course_cert.pack(side="right", padx=5)
        # تحديث القائمة عند الضغط
        self.combo_course_cert.bind('<Button-1>', lambda e: self.reload_courses_cert())

        # زر العرض
        tk.Button(
            control_frame, text="عرض الطلاب الناجحين", bg=self.colors["accent"], fg="white", font=("Segoe UI", 9, "bold"),
            command=self.load_cert_students
        ).pack(side="right", padx=15)
        
        # زر الطباعة
        tk.Button(
            control_frame, text="طباعة الشهادة (PDF)", bg="#27ae60", fg="white", font=("Segoe UI", 9, "bold"),
            command=self.print_certificate
        ).pack(side="left", padx=20)

        # الجدول
        tree_frame = tk.Frame(self.tab_certificates)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("status", "final", "pract", "att", "student", "id")
        self.tree_cert = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
        
        self.tree_cert.heading("id", text="#")
        self.tree_cert.heading("student", text="اسم الطالب")
        self.tree_cert.heading("att", text="الحضور %")
        self.tree_cert.heading("pract", text="العملي")
        self.tree_cert.heading("final", text="الدرجة النهائية")
        self.tree_cert.heading("status", text="الحالة") # ناجح/راسب

        self.tree_cert.column("id", width=0, stretch=tk.NO) # Hidden ID
        self.tree_cert.column("student", width=200, anchor="e")
        self.tree_cert.column("att", width=80, anchor="center")
        self.tree_cert.column("pract", width=80, anchor="center")
        self.tree_cert.column("final", width=100, anchor="center")
        self.tree_cert.column("status", width=100, anchor="center")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree_cert.yview)
        self.tree_cert.configure(yscroll=scrollbar.set)
        
        self.tree_cert.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Label for course status
        self.lbl_course_status = tk.Label(self.tab_certificates, text="", font=("Segoe UI", 10), bg=self.colors["bg_main"])
        self.lbl_course_status.pack(pady=5)

    def reload_courses_cert(self):
        try:
            with MySQLManager() as db:
                courses = db.fetch_all("SELECT course_name FROM courses ORDER BY course_name")
                vals = [c['course_name'] for c in courses]
                self.combo_course_cert['values'] = vals
        except:
             pass

    def load_cert_students(self):
        course_name = self.var_course_cert.get()
        if not course_name:
            messagebox.showwarning("تنبيه", "يرجى اختيار دورة أولاً")
            return

        for item in self.tree_cert.get_children():
            self.tree_cert.delete(item)
            
        self.lbl_course_status.config(text="")

        try:
            with MySQLManager() as db:
                # التحقق من حالة الدورة
                course_info = db.fetch_one("SELECT id, status, start_date, end_date FROM courses WHERE course_name = %s", (course_name,))
                if not course_info: return
                
                cid = course_info['id']
                c_status = course_info['status']
                
                status_text = "منتهية" if c_status in ['finished', 'منتهية'] else "نشطة_جارية"
                fg_color = "green" if c_status in ['finished', 'منتهية'] else "red"
                self.lbl_course_status.config(text=f"حالة الدورة: {status_text}", fg=fg_color)
                
                if c_status not in ['finished', 'منتهية']:
                    messagebox.showwarning("تنبيه للدورة", "هذه الدورة لا تزال قيد التشغيل (غير منتهية).\nالنظام يوصي بإصدار الشهادات فقط للدورات المنتهية.")

                # جلب الطلاب
                query = """
                    SELECT e.id as enrollment_id, s.name, e.practical_score
                    FROM enrollments e 
                    JOIN students s ON e.student_id = s.id 
                    WHERE e.course_id = %s AND e.status NOT IN ('ملغى', 'منسحب')
                """
                enrollments = db.fetch_all(query, (cid,))

                for enr in enrollments:
                    eid = enr['enrollment_id']
                    name = enr['name']
                    pract = float(enr['practical_score']) if enr['practical_score'] is not None else 0.0
                    
                    # الحضور
                    stats = db.fetch_all("SELECT status, COUNT(*) as count FROM attendance WHERE enrollment_id = %s GROUP BY status", (eid,))
                    present_count = sum(s['count'] for s in stats if s['status'] in ['present', 'late', 'excused'])
                    total_sessions = sum(s['count'] for s in stats)
                    att_pct = (present_count / total_sessions * 100) if total_sessions > 0 else 0.0
                    
                    final_score = (att_pct * 0.30) + (pract * 0.70)
                    
                    # حالة النجاح (افتراض 50% للنجاح)
                    pass_status = "ناجح" if final_score >= 50 else "راسب"
                    
                    if final_score >= 50:
                        self.tree_cert.insert("", "end", values=(
                            pass_status,
                            f"{final_score:.2f}",
                            f"{pract:.2f}",
                            f"{att_pct:.1f}%",
                            name,
                            eid
                        ))

        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ أثناء تحميل البيانات: {e}")

    def print_certificate(self):
        selection = self.tree_cert.selection()
        if not selection:
            messagebox.showwarning("تنبيه", "يرجى اختيار طالب من القائمة")
            return
            
        try:
            with MySQLManager() as db:
                # التحقق مرة أخرى من حالة الدورة
                course_name = self.var_course_cert.get()
                c_info = db.fetch_one("SELECT status FROM courses WHERE course_name = %s", (course_name,))
                if c_info and c_info['status'] not in ['finished', 'منتهية']:
                    if not messagebox.askyesno("تحذير أخير", "حالة الدورة ليست 'منتهية'.\nهل أنت متأكد تماماً أنك تريد إصدار شهادة الآن؟؟"):
                        return

                # يمكن اختيار عدة طلاب - حالياً واحد
                item = selection[0] 
                vals = self.tree_cert.item(item)['values']
                student_name = vals[4]
                final_score = vals[1]
                
                # تفاصيل الدورة
                course_details = db.fetch_one("SELECT start_date, end_date FROM courses WHERE course_name = %s", (course_name,))
                s_date = course_details['start_date'] if course_details else ".."
                e_date = course_details['end_date'] if course_details else ".."

            # حفظ ملف PDF
            file_path = filedialog.asksaveasfilename(
                defaultextension=".pdf", 
                filetypes=[("PDF files", "*.pdf")],
                initialfile=f"Certificate_{student_name}.pdf"
            )
            if not file_path: return

            # إعداد مساحة العمل (Landscape)
            # Letter landscape size: 792 x 612
            c = canvas.Canvas(file_path, pagesize=landscape(letter))
            width, height = landscape(letter) 
            
            # تسجيل الخط
            try:
                pdfmetrics.registerFont(TTFont('Arial', 'arial.ttf'))
                font_name = 'Arial'
            except:
                font_name = 'Helvetica'
                messagebox.showerror("خطأ", "ملف الخط Arial مفقود.")
            
            # --- الإطار ---
            c.setLineWidth(4)
            c.setStrokeColorRGB(0.1, 0.2, 0.4) # Dark Blue
            c.rect(20, 20, width-40, height-40) # Outer
            
            c.setLineWidth(1)
            c.setStrokeColorRGB(0.8, 0.7, 0.3) # Goldish
            c.rect(28, 28, width-56, height-56) # Inner decoration

            # --- المحتوى ---
            # اسم المعهد
            c.setFont(font_name, 22)
            c.setFillColorRGB(0.2, 0.2, 0.2)
            # Centered at top
            c.drawCentredString(width/2, height - 80, self._get_ar_text("مركز التميز للغات والحاسوب")) # اسم افتراضي
            
            # عنوان الشهادة
            c.setFont(font_name, 40)
            c.setFillColorRGB(0.1, 0.2, 0.5)
            c.drawCentredString(width/2, height - 160, self._get_ar_text("شهادة إتمام دورة"))
            
            # النص التمهيدي
            c.setFont(font_name, 18)
            c.setFillColorRGB(0, 0, 0)
            c.drawRightString(width/2 + 150, height - 230, self._get_ar_text(":تشهد إدارة المركز بأن المتدرب/ة"))
            
            # اسم الطالب
            c.setFont(font_name, 32)
            c.setFillColorRGB(0.7, 0.5, 0.1) # Gold color for name
            c.drawCentredString(width/2, height - 280, self._get_ar_text(student_name))
            
            # تفاصيل الإنجاز
            c.setFont(font_name, 16)
            c.setFillColorRGB(0, 0, 0)
            
            line1 = f"قد اجتاز بنجاح دورة: {course_name}"
            c.drawCentredString(width/2, height - 340, self._get_ar_text(line1))
            
            line2 = f"بتقدير نهائي: {final_score} / 100"
            c.drawCentredString(width/2, height - 370, self._get_ar_text(line2))
            
            line3 = f"وذلك في الفترة من {s_date} إلى {e_date}"
            c.drawCentredString(width/2, height - 400, self._get_ar_text(line3))
            
            # التواقيع
            y_sig = 80
            c.setFont(font_name, 14)
            c.drawRightString(width - 150, y_sig, self._get_ar_text("مدير المركز"))
            c.drawString(150, y_sig, self._get_ar_text("المدرب"))
            
            c.line(width - 250, y_sig - 40, width - 100, y_sig - 40)
            c.line(100, y_sig - 40, 250, y_sig - 40)
            
            # تاريخ الإصدار
            c.setFont('Helvetica', 9)
            c.setFillColorRGB(0.5, 0.5, 0.5)
            c.drawCentredString(width/2, 40, f"Issued: {date.today()}")

            c.save()
            messagebox.showinfo("نجاح", "تم طباعة الشهادة بنجاح")

        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ أثناء الطباعة: {e}")
