import tkinter as tk
from tkinter import ttk, messagebox
from mysql_manager import MySQLManager
from datetime import date
from tkcalendar import DateEntry

class AttendanceManagementView:
    def __init__(self, parent_frame):
        self.parent = parent_frame
        
        # الألوان
        self.colors = {
            "bg_main": "#eef2f3",
            "accent": "#2575fc",
            "text_dark": "#2c3e50",
            "white": "#ffffff",
            "danger": "#e74c3c",
            "success": "#2ecc71",
            "warning": "#f39c12"
        }
        
        self.courses_map = {}
        self.current_enrollments = [] # لتخزين بيانات الطلاب المعروضين حالياً
        
        self.setup_ui()
        self.load_courses()

    def filter_courses(self, event):
        if event.keysym in ['Up', 'Down', 'Left', 'Right', 'Return', 'BackSpace', 'Escape']:
            return
        typed = self.var_course.get()
        if typed == '':
            data = list(self.courses_map.keys())
        else:
            data = [item for item in self.courses_map.keys() if typed.lower() in item.lower()]
        self.combo_course['values'] = data

    def setup_ui(self):
        # عنوان الصفحة
        header_frame = tk.Frame(self.parent, bg=self.colors["bg_main"])
        header_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(
            header_frame,
            text="إدارة الحضور والغياب",
            font=("Segoe UI", 20, "bold"),
            bg=self.colors["bg_main"],
            fg=self.colors["text_dark"]
        ).pack(side="right")

        # --- شريط التحكم العلوي (اختيار الدورة والتاريخ) ---
        control_frame = tk.Frame(self.parent, bg=self.colors["white"], bd=1, relief="solid")
        control_frame.pack(fill="x", pady=(0, 10), ipady=10)

        # اختيار الدورة
        tk.Label(control_frame, text="اختر الدورة:", bg="white", font=("Segoe UI", 10, "bold")).pack(side="right", padx=10)
        self.var_course = tk.StringVar()
        self.combo_course = ttk.Combobox(control_frame, textvariable=self.var_course, width=30)
        self.combo_course.pack(side="right", padx=10)
        self.combo_course.bind("<<ComboboxSelected>>", self.on_course_change)
        self.combo_course.bind('<KeyRelease>', self.filter_courses)

        # اختيار التاريخ
        tk.Label(control_frame, text="التاريخ:", bg="white", font=("Segoe UI", 10, "bold")).pack(side="right", padx=10)
        self.entry_date = DateEntry(control_frame, width=15, background='darkblue', foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.entry_date.set_date(date.today())
        self.entry_date.pack(side="right", padx=10)

        # زر التحميل
        tk.Button(
            control_frame, text="تحميل القائمة", bg=self.colors["accent"], fg="white", 
            font=("Segoe UI", 10, "bold"), command=self.load_attendance_list
        ).pack(side="right", padx=20)

        # --- قائمة الطلاب والحضور (Treeview) ---
        tree_frame = tk.Frame(self.parent)
        tree_frame.pack(fill="both", expand=True)

        columns = ("notes", "status", "student_name", "enrollment_id")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
        
        self.tree.heading("notes", text="ملاحظات")
        self.tree.heading("status", text="الحالة")
        self.tree.heading("student_name", text="اسم الطالب")
        self.tree.heading("enrollment_id", text="ID")

        self.tree.column("notes", width=200, anchor="e")
        self.tree.column("status", width=100, anchor="center")
        self.tree.column("student_name", width=250, anchor="e")
        self.tree.column("enrollment_id", width=0, stretch=tk.NO) # مخفي

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # ربط النقر لتحديد الطالب
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

        # --- أزرار الإجراءات (أسفل القائمة) ---
        action_frame = tk.Frame(self.parent, bg=self.colors["bg_main"])
        action_frame.pack(fill="x", pady=20)

        tk.Label(action_frame, text="تحديد الحالة للمختارين:", bg=self.colors["bg_main"], font=("Segoe UI", 10)).pack(side="right", padx=10)

        tk.Button(action_frame, text="حاضر (Present)", bg=self.colors["success"], fg="white", width=15, command=lambda: self.set_status("present")).pack(side="right", padx=5)
        tk.Button(action_frame, text="غائب (Absent)", bg=self.colors["danger"], fg="white", width=15, command=lambda: self.set_status("absent")).pack(side="right", padx=5)
        tk.Button(action_frame, text="متأخر (Late)", bg=self.colors["warning"], fg="white", width=15, command=lambda: self.set_status("late")).pack(side="right", padx=5)
        tk.Button(action_frame, text="معذور (Excused)", bg="#95a5a6", fg="white", width=15, command=lambda: self.set_status("excused")).pack(side="right", padx=5)

        # حقل الملاحظات
        tk.Label(action_frame, text="ملاحظة:", bg=self.colors["bg_main"]).pack(side="right", padx=(20, 5))
        self.var_note = tk.StringVar()
        ttk.Entry(action_frame, textvariable=self.var_note, width=30).pack(side="right", padx=5)
        tk.Button(action_frame, text="حفظ الملاحظة", command=self.save_note).pack(side="right", padx=5)

    def load_courses(self):
        try:
            with MySQLManager() as db:
                # جلب الدورات النشطة فقط (استثناء المنتهية)
                courses = db.fetch_all("SELECT id, course_name FROM courses WHERE status NOT IN ('finished', 'منتهية') ORDER BY course_name")
                self.courses_map = {c['course_name']: c['id'] for c in courses}
                self.combo_course['values'] = list(self.courses_map.keys())
        except Exception as e:
            messagebox.showerror("خطأ", f"فشل تحميل الدورات: {e}")

    def on_course_change(self, event):
        # عند تغيير الدورة، يمكننا مسح القائمة الحالية
        for item in self.tree.get_children():
            self.tree.delete(item)

    def load_attendance_list(self):
        course_name = self.var_course.get()
        selected_date = self.entry_date.get_date()
        
        # التحقق من التاريخ المستقبلي
        if selected_date > date.today():
            messagebox.showwarning("تاريخ غير صحيح", "عذراً، لا يمكن تسجيل الحضور أو عرض البيانات لتاريخ مستقبلي.\nيرجى اختيار تاريخ اليوم أو تاريخ سابق.")
            return

        if not course_name:
            messagebox.showwarning("تنبيه", "يرجى اختيار الدورة أولاً")
            return
            
        course_id = self.courses_map.get(course_name)
        if not course_id:
            messagebox.showwarning("تنبيه", "الدورة المختارة غير موجودة في النظام")
            return
        
        # مسح القائمة
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            with MySQLManager() as db:
                # 1. جلب جميع الطلاب المسجلين في الدورة (Enrollments)
                # 2. جلب سجل الحضور لهذا اليوم (LEFT JOIN)
                query = """
                    SELECT 
                        e.id as enrollment_id, 
                        s.name as student_name,
                        a.status,
                        a.notes
                    FROM enrollments e
                    JOIN students s ON e.student_id = s.id
                    LEFT JOIN attendance a ON e.id = a.enrollment_id AND a.date = %s
                    WHERE e.course_id = %s AND e.status IN ('active', 'نشط')
                    ORDER BY s.id ASC
                """
                results = db.fetch_all(query, (selected_date, course_id))
                
                if not results:
                    messagebox.showinfo("معلومة", "لا يوجد طلاب مسجلين في هذه الدورة")
                    return

                for row in results:
                    # الحالة الافتراضية إذا لم يتم رصدها هي "غير محدد" للعرض، أو يمكن اعتبارها "present" افتراضياً عند الحفظ
                    status = row['status'] if row['status'] else "غير محدد"
                    notes = row['notes'] if row['notes'] else ""
                    
                    self.tree.insert("", "end", values=(
                        notes,
                        status,
                        row['student_name'],
                        row['enrollment_id']
                    ))
                    
        except Exception as e:
            messagebox.showerror("خطأ", f"فشل تحميل القائمة: {e}")

    def set_status(self, new_status):
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showwarning("تنبيه", "يرجى تحديد طالب أو أكثر من القائمة")
            return

        selected_date = self.entry_date.get_date()
        
        try:
            with MySQLManager() as db:
                for item in selected_items:
                    values = self.tree.item(item)['values']
                    # values: (notes, status, student_name, enrollment_id)
                    # enrollment_id هو العنصر الرابع (index 3) ولكنه مخفي، دعنا نتأكد من ترتيب الأعمدة في setup_ui
                    # columns = ("notes", "status", "student_name", "enrollment_id")
                    enrollment_id = values[3]
                    
                    # التحقق هل يوجد سجل لهذا الطالب في هذا اليوم
                    check_query = "SELECT id FROM attendance WHERE enrollment_id = %s AND date = %s"
                    existing = db.fetch_one(check_query, (enrollment_id, selected_date))
                    
                    if existing:
                        # تحديث
                        update_query = "UPDATE attendance SET status = %s WHERE id = %s"
                        db.execute_update(update_query, (new_status, existing['id']))
                    else:
                        # إدخال جديد
                        insert_query = "INSERT INTO attendance (enrollment_id, date, status) VALUES (%s, %s, %s)"
                        db.execute_update(insert_query, (enrollment_id, selected_date, new_status))
                    
                    # تحديث الواجهة
                    current_values = list(values)
                    current_values[1] = new_status # status index is 1
                    self.tree.item(item, values=current_values)
                    
        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ أثناء الحفظ: {e}")

    def save_note(self):
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showwarning("تنبيه", "يرجى تحديد طالب لإضافة ملاحظة")
            return
            
        if len(selected_items) > 1:
            messagebox.showwarning("تنبيه", "يرجى تحديد طالب واحد فقط للملاحظات")
            return

        note_text = self.var_note.get().strip()
        selected_date = self.entry_date.get_date()
        item = selected_items[0]
        values = self.tree.item(item)['values']
        enrollment_id = values[3] # enrollment_id index is 3
        
        try:
            with MySQLManager() as db:
                check_query = "SELECT id FROM attendance WHERE enrollment_id = %s AND date = %s"
                existing = db.fetch_one(check_query, (enrollment_id, selected_date))
                
                if existing:
                    update_query = "UPDATE attendance SET notes = %s WHERE id = %s"
                    db.execute_update(update_query, (note_text, existing['id']))
                else:
                    # إذا لم يكن هناك سجل حضور، ننشئ واحداً مع حالة افتراضية (مثلاً حاضر)
                    insert_query = "INSERT INTO attendance (enrollment_id, date, status, notes) VALUES (%s, %s, 'present', %s)"
                    db.execute_update(insert_query, (enrollment_id, selected_date, note_text))
                
                # تحديث الواجهة
                current_values = list(values)
                current_values[0] = note_text # notes index is 0
                self.tree.item(item, values=current_values)
                
                messagebox.showinfo("نجاح", "تم حفظ الملاحظة")
                self.var_note.set("") # مسح الحقل
        except Exception as e:
            messagebox.showerror("خطأ", f"فشل حفظ الملاحظة: {e}")

    def on_tree_select(self, event):
        selected_items = self.tree.selection()
        if len(selected_items) == 1:
            values = self.tree.item(selected_items[0])['values']
            # عرض الملاحظة الحالية في الحقل
            self.var_note.set(values[3])
