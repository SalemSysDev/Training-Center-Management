import tkinter as tk
from tkinter import ttk, messagebox
from mysql_manager import MySQLManager

class EvaluationManagementView:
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
        self.setup_ui()
        self.load_courses()

    def setup_ui(self):
        # عنوان الصفحة
        header_frame = tk.Frame(self.parent, bg=self.colors["bg_main"])
        header_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(
            header_frame,
            text="إدارة التقييمات والنتائج",
            font=("Segoe UI", 20, "bold"),
            bg=self.colors["bg_main"],
            fg=self.colors["text_dark"]
        ).pack(side="right")

        # --- نظام التبويبات ---
        self.notebook = ttk.Notebook(self.parent)
        self.notebook.pack(fill="both", expand=True, padx=5, pady=5)

        # تبويب 1: رصد الدرجات (العملي والنهائي)
        self.tab_scores = tk.Frame(self.notebook, bg=self.colors["bg_main"])
        self.notebook.add(self.tab_scores, text="   رصد الدرجات والنتائج   ")
        self.setup_scores_tab()

        # تبويب 2: التقييم السلوكي/الملاحظات
        self.tab_reviews = tk.Frame(self.notebook, bg=self.colors["bg_main"])
        self.notebook.add(self.tab_reviews, text="   التقييم السلوكي والملاحظات   ")
        self.setup_reviews_tab()

    # =============================================================================================
    # TAB 1: Grading / Scores (Logic from original file)
    # =============================================================================================
    def setup_scores_tab(self):
        # --- قسم التحكم واختيار الدورة ---
        control_frame = tk.Frame(self.tab_scores, bg=self.colors["white"], bd=1, relief="solid")
        control_frame.pack(fill="x", pady=(0, 10), ipady=10)

        # اختيار الدورة
        tk.Label(control_frame, text=": اختر الدورة", bg="white", font=("Segoe UI", 10, "bold")).pack(side="right", padx=10)
        self.var_course_score = tk.StringVar()
        self.combo_course_score = ttk.Combobox(control_frame, textvariable=self.var_course_score, width=35, state="readonly")
        self.combo_course_score.pack(side="right", padx=10)
        self.combo_course_score.bind("<<ComboboxSelected>>", self.on_course_change_score)

        tk.Button(
            control_frame, text="تحديث القائمة", bg=self.colors["accent"], fg="white", 
            command=self.load_students_list_score
        ).pack(side="right", padx=10)

        # --- قسم إدخال الدرجة ---
        input_frame = tk.Frame(self.tab_scores, bg=self.colors["white"], bd=1, relief="solid")
        input_frame.pack(fill="x", pady=10, ipady=10)
        
        tk.Label(input_frame, text=": الطالب المحدد", bg="white").pack(side="right", padx=10)
        self.var_student_name_score = tk.StringVar(value="-- اختر طالباً --")
        tk.Entry(input_frame, textvariable=self.var_student_name_score, state="readonly", width=30, justify="right").pack(side="right", padx=10)
        
        tk.Label(input_frame, text=": الدرجة العملية (من 100)", bg="white").pack(side="right", padx=10)
        self.var_practical_score = tk.DoubleVar(value=0.0)
        tk.Entry(input_frame, textvariable=self.var_practical_score, width=10).pack(side="right", padx=5)
        
        tk.Button(
            input_frame, text="حفظ الدرجة", bg=self.colors["success"], fg="white", font=("Segoe UI", 10, "bold"),
            command=self.save_score
        ).pack(side="right", padx=20)
        
        tk.Label(input_frame, text="* الدرجة النهائية تحسب تلقائياً: 30% حضور + 70% عملي", bg="white", fg="#7f8c8d").pack(side="left", padx=10)

        # --- جدول الطلاب ---
        tree_frame = tk.Frame(self.tab_scores)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("final_score", "practical_score", "att_pct", "att_days", "student", "id")
        self.tree_score = ttk.Treeview(tree_frame, columns=columns, show="headings")
        
        self.tree_score.heading("id", text="ID")
        self.tree_score.heading("student", text="اسم الطالب")
        self.tree_score.heading("att_days", text="أيام الحضور")
        self.tree_score.heading("att_pct", text="نسبة الحضور (30%)")
        self.tree_score.heading("practical_score", text="العملي (70%)")
        self.tree_score.heading("final_score", text="النهائية")

        self.tree_score.column("id", width=0, stretch=tk.NO)
        self.tree_score.column("student", width=200, anchor="e")
        self.tree_score.column("att_days", width=100, anchor="center")
        self.tree_score.column("att_pct", width=120, anchor="center")
        self.tree_score.column("practical_score", width=120, anchor="center")
        self.tree_score.column("final_score", width=120, anchor="center")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree_score.yview)
        self.tree_score.configure(yscroll=scrollbar.set)
        
        self.tree_score.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.tree_score.bind("<<TreeviewSelect>>", self.on_tree_select_score)

    # =============================================================================================
    # TAB 2: Reviews / Feedback (New Logic)
    # =============================================================================================
    def setup_reviews_tab(self):
        # --- قسم التحكم واختيار الدورة ---
        control_frame = tk.Frame(self.tab_reviews, bg=self.colors["white"], bd=1, relief="solid")
        control_frame.pack(fill="x", pady=(0, 10), ipady=10)

        # اختيار الدورة
        tk.Label(control_frame, text=": اختر الدورة", bg="white", font=("Segoe UI", 10, "bold")).pack(side="right", padx=10)
        self.var_course_review = tk.StringVar()
        self.combo_course_review = ttk.Combobox(control_frame, textvariable=self.var_course_review, width=35, state="readonly")
        self.combo_course_review.pack(side="right", padx=10)
        self.combo_course_review.bind("<<ComboboxSelected>>", self.on_course_change_review)

        tk.Button(
            control_frame, text="تحديث القائمة", bg=self.colors["accent"], fg="white", 
            command=self.load_students_list_review
        ).pack(side="right", padx=10)

        # --- قسم إدخال التقييم ---
        input_frame = tk.Frame(self.tab_reviews, bg=self.colors["white"], bd=1, relief="solid")
        input_frame.pack(fill="x", pady=10, ipady=10)
        
        # الصف الأول: الطالب + النجوم
        row1 = tk.Frame(input_frame, bg="white")
        row1.pack(fill="x", pady=5)
        
        tk.Label(row1, text=": الطالب المحدد", bg="white").pack(side="right", padx=10)
        self.var_student_name_review = tk.StringVar(value="-- اختر طالباً --")
        tk.Entry(row1, textvariable=self.var_student_name_review, state="readonly", width=30, justify="right").pack(side="right", padx=10)

        tk.Label(row1, text=": التقييم (1-5)", bg="white").pack(side="right", padx=10)
        self.var_rating = tk.IntVar(value=5)
        rating_combo = ttk.Combobox(row1, textvariable=self.var_rating, values=[1, 2, 3, 4, 5], state="readonly", width=5)
        rating_combo.pack(side="right", padx=5)

        # الصف الثاني: الملاحظات + زر الحفظ
        row2 = tk.Frame(input_frame, bg="white")
        row2.pack(fill="x", pady=5)
        
        tk.Label(row2, text=": ملاحظات/تعليق", bg="white").pack(side="right", padx=10)
        self.txt_comment = tk.Entry(row2, width=60, justify="right")
        self.txt_comment.pack(side="right", padx=10)
        
        tk.Button(
            row2, text="حفظ التقييم", bg=self.colors["warning"], fg="white", font=("Segoe UI", 10, "bold"),
            command=self.save_review
        ).pack(side="left", padx=20)

        # --- جدول الطلاب والتقييمات ---
        tree_frame = tk.Frame(self.tab_reviews)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("comment", "rating", "student", "student_id", "course_id")
        self.tree_review = ttk.Treeview(tree_frame, columns=columns, show="headings")
        
        self.tree_review.heading("student", text="اسم الطالب")
        self.tree_review.heading("rating", text="التقييم (5)")
        self.tree_review.heading("comment", text="ملاحظات")
        
        self.tree_review.column("student", width=200, anchor="e")
        self.tree_review.column("rating", width=80, anchor="center")
        self.tree_review.column("comment", width=400, anchor="e")
        
        self.tree_review.column("student_id", width=0, stretch=tk.NO)
        self.tree_review.column("course_id", width=0, stretch=tk.NO)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree_review.yview)
        self.tree_review.configure(yscroll=scrollbar.set)
        
        self.tree_review.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.tree_review.bind("<<TreeviewSelect>>", self.on_tree_select_review)

    # =============================================================================================
    # SHARED / SYSTEM
    # =============================================================================================
    def load_courses(self):
        try:
            with MySQLManager() as db:
                courses = db.fetch_all("SELECT id, course_name FROM courses ORDER BY course_name")
                self.courses_map = {c['course_name']: c['id'] for c in courses}
                vals = list(self.courses_map.keys())
                self.combo_course_score['values'] = vals
                self.combo_course_review['values'] = vals
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل تحميل الدورات {e}")

    # =============================================================================================
    # TAB 1 LOGIC: SCORES
    # =============================================================================================
    def on_course_change_score(self, event):
        self.load_students_list_score()

    def load_students_list_score(self):
        course_name = self.var_course_score.get()
        if not course_name: return
        course_id = self.courses_map.get(course_name)
        if not course_id: return

        for item in self.tree_score.get_children():
            self.tree_score.delete(item)

        self.var_student_name_score.set("-- اختر طالباً --")
        self.var_practical_score.set(0.0)

        try:
            with MySQLManager() as db:
                query = """
                    SELECT e.id as enrollment_id, s.name, e.practical_score
                    FROM enrollments e
                    JOIN students s ON e.student_id = s.id
                    WHERE e.course_id = %s AND e.status NOT IN ('ملغى', 'منسحب')
                    ORDER BY s.name
                """
                enrollments = db.fetch_all(query, (course_id,))
                
                for enr in enrollments:
                    eid = enr['enrollment_id']
                    name = enr['name']
                    practical = float(enr['practical_score']) if enr['practical_score'] is not None else 0.0
                    
                    stats = db.fetch_all("SELECT status, COUNT(*) as count FROM attendance WHERE enrollment_id = %s GROUP BY status", (eid,))
                    present_count = 0
                    total_sessions = 0
                    for s in stats:
                        count = s['count']
                        total_sessions += count
                        if s['status'] in ['present', 'late', 'excused']: present_count += count
                    
                    att_percentage = (present_count / total_sessions * 100) if total_sessions > 0 else 0.0
                    final_score = (att_percentage * 0.30) + (practical * 0.70)
                    
                    self.tree_score.insert("", "end", values=(
                        f"{final_score:.2f}", f"{practical:.2f}", f"{att_percentage:.1f}%", f"{present_count}/{total_sessions}", name, eid
                    ))
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل تحميل البيانات {e}")

    def on_tree_select_score(self, event):
        selected_items = self.tree_score.selection()
        if not selected_items: return
        values = self.tree_score.item(selected_items[0])['values']
        self.var_student_name_score.set(values[4])
        try: self.var_practical_score.set(float(values[1]))
        except: self.var_practical_score.set(0.0)
        self.selected_enrollment_id = values[5]

    def save_score(self):
        if not hasattr(self, 'selected_enrollment_id') or self.var_student_name_score.get() == "-- اختر طالباً --":
            messagebox.showwarning("تنبيه", "يرجى اختيار طالب أولاً")
            return
        try:
            new_score = float(self.var_practical_score.get())
            if not(0 <= new_score <= 100): raise ValueError
        except:
            messagebox.showerror("خطأ", "الدرجة يجب أن تكون رقماً بين 0 و 100")
            return

        try:
            with MySQLManager() as db:
                db.execute_update("UPDATE enrollments SET practical_score = %s WHERE id = %s", (new_score, self.selected_enrollment_id))
            messagebox.showinfo("نجاح", "تم حفظ الدرجة بنجاح")
            self.load_students_list_score()
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل الحفظ {e}")

    # =============================================================================================
    # TAB 2 LOGIC: REVIEWS
    # =============================================================================================
    def on_course_change_review(self, event):
        self.load_students_list_review()

    def load_students_list_review(self):
        course_name = self.var_course_review.get()
        if not course_name: return
        course_id = self.courses_map.get(course_name)
        
        for item in self.tree_review.get_children():
            self.tree_review.delete(item)

        self.var_student_name_review.set("-- اختر طالباً --")
        self.var_rating.set(5)
        self.txt_comment.delete(0, tk.END)

        try:
            with MySQLManager() as db:
                # Get all students in course (LEFT JOIN with evaluations to see if rated)
                # Note: 'evaluations' table links student_id, course_id
                query = """
                    SELECT s.id as student_id, s.name, ev.rating, ev.comment
                    FROM enrollments e
                    JOIN students s ON e.student_id = s.id
                    LEFT JOIN evaluations ev ON s.id = ev.student_id AND e.course_id = ev.course_id
                    WHERE e.course_id = %s AND e.status NOT IN ('ملغى', 'منسحب')
                    ORDER BY s.name
                """
                results = db.fetch_all(query, (course_id,))
                
                for r in results:
                    rating = r['rating'] if r['rating'] else "-"
                    comment = r['comment'] if r['comment'] else ""
                    self.tree_review.insert("", "end", values=(
                        comment, rating, r['name'], r['student_id'], course_id
                    ))
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل التحميل {e}")

    def on_tree_select_review(self, event):
        selected_items = self.tree_review.selection()
        if not selected_items: return
        values = self.tree_review.item(selected_items[0])['values']
        # values: (comment, rating, name, student_id, course_id)
        
        self.var_student_name_review.set(values[2])
        r = values[1]
        self.var_rating.set(int(r) if r != "-" else 5)
        
        self.txt_comment.delete(0, tk.END)
        self.txt_comment.insert(0, values[0])
        
        self.sel_review_student_id = values[3]
        self.sel_review_course_id = values[4]

    def save_review(self):
        if not hasattr(self, 'sel_review_student_id') or self.var_student_name_review.get() == "-- اختر طالباً --":
            messagebox.showwarning("تنبيه", "يرجى اختيار طالب أولاً")
            return
            
        rating = self.var_rating.get()
        comment = self.txt_comment.get()
        sid = self.sel_review_student_id
        cid = self.sel_review_course_id
        
        try:
            with MySQLManager() as db:
                # Check if exists
                exists = db.fetch_one("SELECT id FROM evaluations WHERE student_id=%s AND course_id=%s", (sid, cid))
                
                if exists:
                    db.execute_update(
                        "UPDATE evaluations SET rating=%s, comment=%s WHERE id=%s",
                        (rating, comment, exists['id'])
                    )
                else:
                    db.execute_update(
                        "INSERT INTO evaluations (student_id, course_id, rating, comment) VALUES (%s, %s, %s, %s)",
                        (sid, cid, rating, comment)
                    )
            
            messagebox.showinfo("نجاح", "تم حفظ التقييم بنجاح")
            self.load_students_list_review()
            
        except Exception as e:
            messagebox.showerror("خطأ", f":فشل الحفظ {e}")
