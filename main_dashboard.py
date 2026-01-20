import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os
from mysql_manager import MySQLManager
from user_management import UserManagementView
from student_management import StudentManagementView
from trainer_management import TrainerManagementView
from course_management import CourseManagementView
from enrollment_management import EnrollmentManagementView
from attendance_management import AttendanceManagementView
from evaluation_management import EvaluationManagementView
from reports_management import ReportsView
from settings_management import SettingsView

class MainDashboard:
    def __init__(self, root, user_data=None):
        self.root = root
        self.root.title("نظام إدارة مراكز التدريب - اللوحة الرئيسية")
        self.root.geometry("1200x700")
        self.root.state('zoomed')  # فتح النافذة بحجم الشاشة الكامل
        
        self.user_data = user_data or {"full_name": "مستخدم", "role": "admin"}
        
        # --- الألوان والسمات ---
        self.colors = {
            "sidebar_bg": "#2c3e50",    # كحلي غامق للقائمة الجانبية
            "sidebar_btn": "#2c3e50",   # لون الزر العادي
            "sidebar_hover": "#34495e", # لون الزر عند التمرير
            "sidebar_active": "#2575fc",# لون الزر النشط
            "header_bg": "#ffffff",     # خلفية الهيدر
            "main_bg": "#eef2f3",       # خلفية المحتوى
            "text_light": "#ecf0f1",    # نص فاتح
            "text_dark": "#2c3e50",     # نص داكن
            "accent": "#2575fc"         # اللون المميز
        }
        
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # متغير لتنظيم إعادة الرسم عند تغيير حجم النافذة
        self.redraw_timer = None
        self.active_page = "dashboard" # تتبع الصفحة النشطة حالياً
        
        # تحميل الأيقونات (سنستخدم نصوص مؤقتاً إذا لم تتوفر الصور)
        self.assets_dir = os.path.join(os.path.dirname(__file__), 'assets')
        
        self.setup_layout()
        self.show_dashboard_home()
        
        # إعادة رسم المخططات عند تغيير حجم النافذة
        self.root.bind("<Configure>", self.trigger_redraw)

    def trigger_redraw(self, event):
        # نتأكد أن الحدث خاص بالنافذة الرئيسية وليس عنصر داخلي
        if event.widget == self.root:
            if self.redraw_timer:
                self.root.after_cancel(self.redraw_timer)
            # ننتظر قليلاً حتى ينتهي المستخدم من تغيير الحجم ثم نرسم
            self.redraw_timer = self.root.after(500, self.draw_charts)

    def setup_layout(self):
        # 1. القائمة الجانبية (Sidebar) - يمين الشاشة لأن التطبيق عربي
        self.sidebar = tk.Frame(self.root, bg=self.colors["sidebar_bg"], width=250)
        self.sidebar.pack(side="right", fill="y")
        self.sidebar.pack_propagate(False) # منع تغيير الحجم تلقائياً
        
        # شعار أو عنوان في القائمة الجانبية
        title_frame = tk.Frame(self.sidebar, bg=self.colors["sidebar_bg"], height=80)
        title_frame.pack(fill="x", pady=20)
        tk.Label(
            title_frame, 
            text="نظام التدريب", 
            font=("Segoe UI", 22, "bold"), 
            bg=self.colors["sidebar_bg"], 
            fg=self.colors["text_light"]
        ).pack()
        
        # فاصل مميز تحت العنوان
        tk.Frame(self.sidebar, bg="#ecf0f1", height=2).pack(fill="x", padx=30, pady=(0, 20))

        # أزرار القائمة
        self.menu_buttons = {}
        self.menu_icons = {} # لتخزين مراجع الصور حتى لا يتم حذفها من الذاكرة

        # قائمة العناصر مع أسماء ملفات الأيقونات المناسبة
        menu_items = [
            ("dashboard", "الرئيسية", "home.png"),
            ("students", "المتدربين", "trainee.png"),
            ("trainers", "المدربين", "teacher.png"),
            ("courses", "الدورات التدريبية", "online-course.png"),
            ("enrollments", "التسجيل والاشتراكات", "registration.png"),
            ("attendance", "الحضور والغياب", "attendance.png"),
            ("evaluations", "التقييمات", "evaluation.png"),
            ("reports", "التقارير", "report.png"),
            ("users", "المستخدمين", "user-setting.png"),
            ("settings", "الإعدادات", "settings.png"),
        ]
        
        # حاوية للأزرار لتوزيعها بالتساوي
        menu_container = tk.Frame(self.sidebar, bg=self.colors["sidebar_bg"])
        menu_container.pack(fill="both", expand=True, pady=(0, 10))

        for key, text, icon_file in menu_items:
            # إخفاء زر المستخدمين لغير المسؤولين
            if key == "users" and self.user_data.get("role") != "admin" and self.user_data.get("role") != "مدير":
                continue

            # إخفاء التقارير عن المدربين
            if key == "reports" and self.user_data.get("role") == "مدرب":
                continue

            # تحميل ومعالجة الأيقونة
            icon_image = None
            try:
                icon_path = os.path.join(self.assets_dir, icon_file)
                if os.path.exists(icon_path):
                    # فتح الصورة وتحويلها لـ RGBA
                    pil_img = Image.open(icon_path).convert("RGBA")
                    # تغيير الحجم إلى 28x28 لزيادة الوضوح
                    pil_img = pil_img.resize((28, 28), Image.Resampling.LANCZOS)
                    
                    # تحويل الأيقونة للون الأبيض بالكامل (للتناسق مع الخلفية الداكنة)
                    # الطريقة: إنشاء صورة بيضاء واستخدام قناة الشفافية (Alpha) كقناع
                    r, g, b, a = pil_img.split()
                    white_bg = Image.new("RGB", pil_img.size, (255, 255, 255))
                    white_bg.putalpha(a)
                    pil_img = white_bg
                    
                    icon_image = ImageTk.PhotoImage(pil_img)
                    self.menu_icons[key] = icon_image # حفظ المرجع
            except Exception as e:
                print(f"Error loading icon {icon_file}: {e}")

            btn = tk.Button(
                menu_container,
                text=f"  {text} ",
                font=("Segoe UI", 11, "bold"), # تكبير الخط قليلاً
                bg=self.colors["sidebar_btn"],
                fg=self.colors["text_light"],
                activebackground=self.colors["sidebar_hover"],
                activeforeground=self.colors["text_light"],
                bd=0,
                anchor="e", # محاذاة النص لليمين
                padx=20, # تقليل الحشوة الجانبية
                pady=0, 
                cursor="hand2",
                image=self.menu_icons.get(key), # إضافة الأيقونة
                compound="right", # الأيقونة على يمين النص (لأننا عربية)
                command=lambda k=key: self.navigate_to(k)
            )
            btn.pack(fill="both", expand=True, pady=1)
            
            # إضافة تأثير التمرير (Hover Effect)
            def on_enter(e, k=key):
                if self.active_page != k:
                    self.menu_buttons[k].config(bg=self.colors["sidebar_hover"])

            def on_leave(e, k=key):
                if self.active_page != k:
                    self.menu_buttons[k].config(bg=self.colors["sidebar_btn"])

            btn.bind("<Enter>", on_enter)
            btn.bind("<Leave>", on_leave)

            self.menu_buttons[key] = btn
            
            # خط فاصل بين الأقسام (أكثر وضوحاً)
            tk.Frame(menu_container, bg="#546e7a", height=1).pack(fill="x")

        # زر تسجيل الخروج
        logout_btn = tk.Button(
            self.sidebar,
            text="  تسجيل الخروج",
            font=("Segoe UI", 11, "bold"),
            bg="#c0392b", # أحمر داكن
            fg=self.colors["text_light"],
            bd=0,
            anchor="e",
            padx=20,
            pady=12,
            cursor="hand2",
            command=self.logout
        )
        logout_btn.pack(side="top", fill="x", pady=0)

        # 2. منطقة المحتوى الرئيسية (Main Content)
        self.main_area = tk.Frame(self.root, bg=self.colors["main_bg"])
        self.main_area.pack(side="left", fill="both", expand=True)
        
        # الهيدر (Header)
        self.header = tk.Frame(self.main_area, bg=self.colors["header_bg"], height=80)
        self.header.pack(side="top", fill="x")
        self.header.pack_propagate(False)
        
        # خط فاصل أسفل الهيدر
        tk.Frame(self.header, bg="#e0e0e0", height=1).pack(side="bottom", fill="x")
        
        # منطقة معلومات المستخدم (تصميم احترافي - بطاقة)
        # خلفية مميزة لبطاقة المستخدم
        user_card_bg = "#e3f2fd" # أزرق فاتح جداً
        
        profile_frame = tk.Frame(self.header, bg=user_card_bg, padx=15, pady=5)
        profile_frame.pack(side="right", padx=20, pady=15)
        
        # أيقونة المستخدم
        tk.Label(
            profile_frame, 
            text="👤", 
            font=("Segoe UI", 22), 
            bg=user_card_bg, 
            fg=self.colors["accent"] # استخدام لون التطبيق المميز
        ).pack(side="right", padx=(10, 0))
        
        # تفاصيل المستخدم (الاسم والدور)
        text_frame = tk.Frame(profile_frame, bg=user_card_bg)
        text_frame.pack(side="right")
        
        tk.Label(
            text_frame,
            text=self.user_data.get('full_name', 'User'),
            font=("Segoe UI", 11, "bold"),
            bg=user_card_bg,
            fg=self.colors["text_dark"]
        ).pack(anchor="e")
        
        tk.Label(
            text_frame,
            text=self.user_data.get('role', 'User'),
            font=("Segoe UI", 9),
            bg=user_card_bg,
            fg="#546e7a"
        ).pack(anchor="e")

        # حاوية الصفحات (Pages Container)
        self.content_frame = tk.Frame(self.main_area, bg=self.colors["main_bg"])
        self.content_frame.pack(fill="both", expand=True, padx=20, pady=20)

    def navigate_to(self, page_key):
        # إلغاء أي عملية رسم معلقة عند الانتقال لتجنب الأخطاء
        if self.redraw_timer:
            self.root.after_cancel(self.redraw_timer)
            self.redraw_timer = None

        self.active_page = page_key # تحديث الصفحة النشطة

        # تحديث مظهر الأزرار (تلوين الزر النشط)
        for key, btn in self.menu_buttons.items():
            if key == page_key:
                btn.config(bg=self.colors["sidebar_active"])
            else:
                btn.config(bg=self.colors["sidebar_btn"])
        
        # مسح المحتوى الحالي
        for widget in self.content_frame.winfo_children():
            widget.destroy()
            
        # عرض الصفحة المطلوبة
        if page_key == "dashboard":
            self.show_dashboard_home()
        elif page_key == "students":
            StudentManagementView(self.content_frame)
        elif page_key == "users":
            UserManagementView(self.content_frame, self.user_data)
        elif page_key == "trainers":
            TrainerManagementView(self.content_frame)
        elif page_key == "courses":
            CourseManagementView(self.content_frame)
        elif page_key == "enrollments":
            EnrollmentManagementView(self.content_frame)
        elif page_key == "attendance":
            AttendanceManagementView(self.content_frame)
        elif page_key == "evaluations":
            EvaluationManagementView(self.content_frame)
        elif page_key == "reports":
            ReportsView(self.content_frame)
        elif page_key == "settings":
            SettingsView(self.content_frame, self.user_data)
        else:
            self.show_placeholder(f"صفحة {page_key}")

    def show_dashboard_home(self):
        # عنوان الصفحة
        tk.Label(
            self.content_frame,
            text="لوحة التحكم الرئيسية",
            font=("Segoe UI", 24, "bold"),
            bg=self.colors["main_bg"],
            fg=self.colors["text_dark"]
        ).pack(anchor="e", pady=(0, 20))
        
        # بطاقات الإحصائيات (Cards)
        stats_frame = tk.Frame(self.content_frame, bg=self.colors["main_bg"])
        stats_frame.pack(fill="x")
        
        # --- جلب الإحصائيات من قاعدة البيانات ---
        stats = {
            "students": 0,
            "courses": 0,
            "trainers": 0,
            "revenue": 0.0
        }
        
        try:
            with MySQLManager() as db:
                # عدد الطلاب
                res_students = db.fetch_one("SELECT COUNT(*) as cnt FROM students")
                if res_students: stats["students"] = res_students["cnt"]
                
                # عدد الدورات
                res_courses = db.fetch_one("SELECT COUNT(*) as cnt FROM courses")
                if res_courses: stats["courses"] = res_courses["cnt"]
                
                # عدد المدربين
                res_trainers = db.fetch_one("SELECT COUNT(*) as cnt FROM trainers")
                if res_trainers: stats["trainers"] = res_trainers["cnt"]
                
                # الإيرادات (المدفوعة فقط)
                query_rev = """
                    SELECT SUM(c.price) as total 
                    FROM enrollments e 
                    JOIN courses c ON e.course_id = c.id 
                    WHERE e.payment_status IN ('paid', 'مدفوع')
                """
                res_rev = db.fetch_one(query_rev)
                if res_rev and res_rev["total"]: 
                    stats["revenue"] = float(res_rev["total"])
                
        except Exception as e:
            print(f"Error fetching stats: {e}")

        # دالة مساعدة لإنشاء البطاقات بتصميم احترافي
        def create_card(parent, title, value, color, icon):
            # إطار البطاقة مع حدود ناعمة بدلاً من الأسود الصلب
            card = tk.Frame(parent, bg="white", highlightbackground="#e0e0e0", highlightthickness=1)
            card.pack(side="right", padx=10, fill="both", expand=True, ipady=10)
            
            # شريط ملون جانبي (يمين) لتمييز البطاقة
            tk.Frame(card, bg=color, width=5).pack(side="right", fill="y")
            
            # حاوية المحتوى
            content_frame = tk.Frame(card, bg="white")
            content_frame.pack(side="right", fill="both", expand=True, padx=15, pady=10)
            
            # العنوان (أعلى اليمين)
            tk.Label(
                content_frame, text=title, font=("Segoe UI", 11), 
                bg="white", fg="#7f8c8d"
            ).pack(anchor="e")
            
            # القيمة (أسفل العنوان)
            tk.Label(
                content_frame, text=value, font=("Segoe UI", 24, "bold"), 
                bg="white", fg=self.colors["text_dark"]
            ).pack(anchor="e")
            
            # الأيقونة (على اليسار)
            tk.Label(
                card, text=icon, font=("Segoe UI", 35), 
                bg="white", fg=color # استخدام نفس لون البطاقة للأيقونة لزيادة الوضوح
            ).pack(side="left", padx=20)

        # عرض البطاقات بالقيم الحقيقية مع أيقونات
        create_card(stats_frame, "إجمالي المتدربين", str(stats["students"]), "#3498db", "👥")
        create_card(stats_frame, "الدورات التدريبية", str(stats["courses"]), "#2ecc71", "📚")
        create_card(stats_frame, "المدربين", str(stats["trainers"]), "#e67e22", "👔")
        create_card(stats_frame, "الإيرادات المحصلة", f"{stats['revenue']:,.0f} $", "#9b59b6", "💰")

        # --- قسم الرسوم البيانية (Charts Section) ---
        # إضافة لمسة احترافية: رسوم بيانية توضح الأداء
        
        charts_container = tk.Frame(self.content_frame, bg=self.colors["main_bg"])
        charts_container.pack(fill="both", expand=True, pady=20)

        # 1. مخطط عمودي: تقييمات الدورات (Bar Chart)
        eval_frame = tk.Frame(charts_container, bg="white", padx=20, pady=20, highlightbackground="#e0e0e0", highlightthickness=1)
        eval_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        tk.Label(eval_frame, text="تقييمات الدورات (متوسط)", font=("Segoe UI", 14, "bold"), bg="white", fg=self.colors["text_dark"]).pack(anchor="n", pady=(0, 10))
        
        self.canvas_eval = tk.Canvas(eval_frame, bg="white", highlightthickness=0)
        self.canvas_eval.pack(fill="both", expand=True)
        
        # 2. مخطط عمودي: أكثر الدورات طلباً (Bar Chart)
        bar_frame = tk.Frame(charts_container, bg="white", padx=20, pady=20, highlightbackground="#e0e0e0", highlightthickness=1)
        bar_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        tk.Label(bar_frame, text="الدورات الأكثر طلباً", font=("Segoe UI", 14, "bold"), bg="white", fg=self.colors["text_dark"]).pack(anchor="n", pady=(0, 10))
        
        self.canvas_bar = tk.Canvas(bar_frame, bg="white", highlightthickness=0)
        self.canvas_bar.pack(fill="both", expand=True)

        # استدعاء دالة الرسم بعد وقت قصير لضمان تحميل العناصر
        self.root.after(500, self.draw_charts)

    def show_placeholder(self, title):
        tk.Label(
            self.content_frame,
            text=title,
            font=("Segoe UI", 24, "bold"),
            bg=self.colors["main_bg"],
            fg=self.colors["text_dark"]
        ).pack(anchor="e", pady=(0, 20))
        
        tk.Label(
            self.content_frame,
            text="جاري العمل على هذه الصفحة...",
            font=("Segoe UI", 14),
            bg=self.colors["main_bg"],
            fg="#7f8c8d"
        ).pack(pady=50)

    def logout(self):
        if messagebox.askyesno("تسجيل الخروج", "هل أنت متأكد أنك تريد تسجيل الخروج؟"):
            self.root.destroy()
            # يمكن هنا إعادة فتح نافذة تسجيل الدخول إذا لزم الأمر

    def draw_charts(self):
        # التأكد من وجود الكانفاس وأن الصفحة الحالية هي لوحة التحكم
        # إذا تم تدمير الكانفاس (بسبب الانتقال لصفحة أخرى)، نتوقف
        try:
            if not hasattr(self, 'canvas_eval') or not hasattr(self, 'canvas_bar'):
                return
            
            # التحقق من أن الكانفاس لا يزال موجوداً في الذاكرة
            if not self.canvas_eval.winfo_exists() or not self.canvas_bar.winfo_exists():
                return

            # مسح الرسومات القديمة
            self.canvas_eval.delete("all")
            self.canvas_bar.delete("all")
        except tk.TclError:
            # إذا حدث خطأ أثناء الوصول للكانفاس (لأنه تم حذفه)، نتجاهل الأمر
            return

        try:
            with MySQLManager() as db:
                # --- 1. رسم مخطط التقييمات (Bar Chart) ---
                # جلب متوسط التقييم لكل دورة
                query_eval = """
                    SELECT c.course_name, AVG(ev.rating) as avg_rating
                    FROM courses c
                    JOIN evaluations ev ON c.id = ev.course_id
                    GROUP BY c.id
                    ORDER BY avg_rating DESC
                    LIMIT 5
                """
                eval_data = db.fetch_all(query_eval)
                
                c_width = self.canvas_eval.winfo_width()
                c_height = self.canvas_eval.winfo_height()
                
                if eval_data:
                    max_val = 5 # التقييم من 5
                    bar_width = 40
                    spacing = 30
                    start_x = c_width - 50 # نبدأ من اليمين
                    base_y = c_height - 40
                    
                    for item in eval_data:
                        rating = float(item['avg_rating'])
                        height = (rating / max_val) * (c_height - 80)
                        
                        # تحديد اللون بناءً على التقييم
                        color = "#2ecc71" if rating >= 4 else "#f1c40f" if rating >= 3 else "#e74c3c"
                        
                        # رسم العمود
                        self.canvas_eval.create_rectangle(
                            start_x - bar_width, base_y - height,
                            start_x, base_y,
                            fill=color, outline=""
                        )
                        
                        # كتابة التقييم فوق العمود
                        self.canvas_eval.create_text(
                            start_x - (bar_width/2), base_y - height - 10,
                            text=f"{rating:.1f}", font=("Segoe UI", 10, "bold")
                        )
                        
                        # كتابة اسم الدورة أسفل العمود
                        self.canvas_eval.create_text(
                            start_x - (bar_width/2), base_y + 5,
                            text=item['course_name'], font=("Segoe UI", 9), width=60, anchor="n"
                        )
                        
                        start_x -= (bar_width + spacing)
                else:
                    self.canvas_eval.create_text(c_width/2, c_height/2, text="لا توجد تقييمات بعد", font=("Segoe UI", 12), fill="#7f8c8d")

                # --- 2. رسم مخطط الدورات الأكثر طلباً (Bar Chart) ---
                courses = db.fetch_all("""
                    SELECT c.course_name, COUNT(e.id) as cnt 
                    FROM courses c 
                    LEFT JOIN enrollments e ON c.id = e.course_id 
                    GROUP BY c.id 
                    ORDER BY cnt DESC 
                    LIMIT 5
                """)
                
                c_width = self.canvas_bar.winfo_width()
                c_height = self.canvas_bar.winfo_height()
                
                if courses:
                    max_val = max(c['cnt'] for c in courses)
                    bar_width = 40
                    spacing = 30
                    start_x = c_width - 50 # نبدأ من اليمين
                    base_y = c_height - 40
                    
                    for item in courses:
                        height = (item['cnt'] / max_val) * (c_height - 80) if max_val > 0 else 0
                        
                        # رسم العمود
                        self.canvas_bar.create_rectangle(
                            start_x - bar_width, base_y - height,
                            start_x, base_y,
                            fill="#3498db", outline=""
                        )
                        
                        # كتابة العدد فوق العمود
                        self.canvas_bar.create_text(
                            start_x - (bar_width/2), base_y - height - 10,
                            text=str(item['cnt']), font=("Segoe UI", 10, "bold")
                        )
                        
                        # كتابة اسم الدورة أسفل العمود
                        self.canvas_bar.create_text(
                            start_x - (bar_width/2), base_y + 5,
                            text=item['course_name'], font=("Segoe UI", 9), width=60, anchor="n"
                        )
                        
                        start_x -= (bar_width + spacing)
                else:
                    self.canvas_bar.create_text(c_width/2, c_height/2, text="لا توجد دورات مسجلة", font=("Segoe UI", 12), fill="#7f8c8d")

        except Exception as e:
            print(f"Error drawing charts: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = MainDashboard(root)
    root.mainloop()
