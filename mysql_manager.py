import pymysql

class MySQLManager:
    """
    كلاس (Class) مسؤول عن إدارة الاتصال بقاعدة بيانات MySQL.
    يوفر هذا الكلاس وظائف جاهزة للإضافة، التعديل، الحذف، والاستعلام 
    دون الحاجة لكتابة كود الاتصال في كل مرة.
    """

    # =================================================================================================
    # 1. إعداد الاتصال (Connection Setup)
    # =================================================================================================

    def __init__(self, host="localhost", user="root", password="", database="training_center_db"):
        """
        دالة البناء (Constructor):
        تقوم فقط بتخزين إعدادات الاتصال (اسم السيرفر، المستخدم، كلمة المرور، واسم القاعدة).
        لا تفتح الاتصال هنا، بل يتم ذلك لاحقاً لضمان الأمان وإدارة الموارد.
        """
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.con = None # متغير لحفظ كائن الاتصال
        self.cur = None # متغير لحفظ "المؤشر" (Cursor) الذي ينفذ الأوامر

    def __enter__(self):
        """
        دالة الدخول (Context Manager Entry):
        يتم استدعاؤها تلقائياً عند استخدام كلمة 'with'.
        وظيفتها: فتح الاتصال فعلياً بقاعدة البيانات.
        """
        try:
            # 1. محاولة الاتصال بسيرفر MySQL
            self.con = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                charset="utf8mb4", # لدعم اللغة العربية بشكل كامل
                cursorclass=pymysql.cursors.DictCursor # لعرض النتائج كقواميس {key: value} بدلاً من مصفوفات
            )
            self.cur = self.con.cursor()

            # 2. إذا تم تحديد اسم  قاعدة بيانات، نقوم بإنشائها إذا لم تكن موجودة ثم نستخدمها
            if self.database:
                self.cur.execute(f"CREATE DATABASE IF NOT EXISTS {self.database}")
                self.cur.execute(f"USE {self.database}")
                print(f"Connected to database: {self.database}")

        except pymysql.err.OperationalError as e:
            print(f"Error: Connection failed or authentication error. (خطأ في الاتصال أو المصادقة) - {e}")
        except pymysql.err.InternalError as e:
            print(f"Error: Internal database error. (خطأ داخلي في قاعدة البيانات) - {e}")
        except pymysql.MySQLError as e:
            print(f"Error: General database error. (خطأ عام في قاعدة البيانات) - {e}")
        return self # نرجع الكائن نفسه لنستخدمه داخل بلوك with

    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        دالة الخروج (Context Manager Exit):
        يتم استدعاؤها تلقائياً عند انتهاء بلوك 'with' أو عند حدوث خطأ.
        وظيفتها: إغلاق الاتصال بأمان لتوفير موارد السيرفر.
        """
        if self.con:
            self.con.close()
            print("Connection closed.")

    # =================================================================================================
    # 2. عمليات الهيكلة وإنشاء الجداول (DDL - Data Definition Language)
    # =================================================================================================

    def execute_ddl(self, sql):
        """
        دالة لتنفيذ أوامر الهيكلة: CREATE TABLE, ALTER TABLE, DROP TABLE.
        الفرق بينها وبين التحديث أنها لا ترجع عدد الصفوف المتأثرة.
        """
        if self.cur:
            try:
                self.cur.execute(sql)
                self.con.commit() # اعتماد التغييرات (حفظ دائم)
                print("DDL Query executed successfully.")
                return True
            except pymysql.err.ProgrammingError as e:
                print(f"Error: SQL Syntax error or table not found. (خطأ في الكود أو الجدول غير موجود) - {e}")
                return False
            except pymysql.err.OperationalError as e:
                print(f"Error: Operational issue. (خطأ تشغيلي) - {e}")
                return False
            except pymysql.MySQLError as e:
                print(f"Error: General error during DDL. (خطأ عام) - {e}")
                return False
        else:
            print("No database connection")
            return False

    def switch_database(self, db_name):
        """
        دالة لتغيير قاعدة البيانات النشطة أثناء العمل.
        """
        if self.cur:
            try:
                self.cur.execute(f"USE {db_name}")
                print(f"Switched to database: {db_name}")
                return True
            except pymysql.MySQLError as e:
                print(f"Error switching database: {e}")
                return False
        else:
            print("No database connection")

    # =================================================================================================
    # 3. عمليات التعديل على البيانات (DML - Insert, Update, Delete)
    # =================================================================================================

    def execute_update(self, sql, params=None):
        """
        أهم دالة للإضافة والتعديل والحذف.
        - sql: جملة الاستعلام (مثال: INSERT INTO users...)
        - params: القيم التي سيتم تعويضها مكان علامات %s (لمنع اختراق SQL Injection)
        """
        if self.cur:
            try:
                # تنفيذ الأمر مع تمرير البيانات بشكل آمن
                self.cur.execute(sql, params or ())
                self.con.commit() # الحفظ
                affected = self.cur.rowcount # عدد الصفوف التي تأثرت (مثلاً عدد المستخدمين المحذوفين)
                print(f"Operation successful. Rows affected: {affected}")
                return affected
            except pymysql.err.IntegrityError as e:
                print(f"Error: Integrity violation (e.g. duplicate email). (تكرار بيانات أو قيد غير صالح) - {e}")
                return None
            except pymysql.err.DataError as e:
                print(f"Error: Invalid data type. (نوع بيانات خاطئ) - {e}")
                return None
            except pymysql.err.ProgrammingError as e:
                print(f"Error: SQL Syntax error. (خطأ في كتابة الاستعلام) - {e}")
                return None
            except pymysql.MySQLError as e:
                print(f"Error: General update error. (خطأ عام أثناء التحديث) - {e}")
                return None
        else:
            print("No database connection")
            return None

    # =================================================================================================
    # 4. عمليات القراءة والاستعلام (DQL - SELECT)
    # =================================================================================================

    def fetch_all(self, sql, params=None):
        """
        جلب **جميع** النتائج المطابقة للاستعلام.
        تستخدم للعرض في الجداول (مثل قائمة الطلاب).
        النتيجة تكون: قائمة من القواميس (List of Dicts).
        """
        if self.cur:
            try:
                self.cur.execute(sql, params or ())
                return self.cur.fetchall()
            except pymysql.err.ProgrammingError as e:
                print(f"Error: SQL Syntax or missing table. (خطأ برمجي) - {e}")
                return None
            except pymysql.err.OperationalError as e:
                print(f"Error: Operational issue. (خطأ تشغيلي) - {e}")
                return None
            except pymysql.MySQLError as e:
                print(f"Error: General fetch error. (خطأ عام في الجلب) - {e}")
                return None
        else:
            print("No database connection")
            return None

    def fetch_one(self, sql, params=None):
        """
        جلب **صف واحد فقط** (النتيجة الأولى).
        تستخدم عند البحث عن شيء محدد (مثل بيانات طالب معين أو تسجيل الدخول).
        النتيجة تكون: قاموس واحد (Dict) أو None إذا لم يوجد.
        """
        if self.cur:
            try:
                self.cur.execute(sql, params or ())
                return self.cur.fetchone()
            except pymysql.err.ProgrammingError as e:
                print(f"Error: SQL Syntax error. - {e}")
                return None
            except pymysql.err.OperationalError as e:
                print(f"Error: Operational issue. - {e}")
                return None
            except pymysql.MySQLError as e:
                print(f"Error: General fetch error. - {e}")
                return None
        else:
            print("No database connection")
            return None

    def fetch_single_value(self, sql, params=None):
        """
        دالة مساعدة لجلب **قيمة واحدة فقط** (رقم أو نص).
        مفيدة للإحصائيات مثل: عدد الطلاب (COUNT)، إجمالي المبيعات (SUM).
        """
        if self.cur:
            try:
                self.cur.execute(sql, params or ())
                result = self.cur.fetchone()
                if result:
                    # نأخذ القيمة الأولى من القاموس بغض النظر عن اسم المفتاح
                    return list(result.values())[0]
                else:
                    return None
            except pymysql.MySQLError as e:
                print(f"Error fetching value: {e}")
                return None
        else:
            print("No database connection")
            return None

    # =================================================================================================
    # 5. أدوات مساعدة (Utilities)
    # =================================================================================================

    def check_table_exists(self, table_name):
        """
        التحقق هل الجدول موجود أم لا.
        """
        if self.cur:
            try:
                self.cur.execute("SHOW TABLES LIKE %s", (table_name,))
                result = self.cur.fetchone()
                return result is not None
            except pymysql.MySQLError as e:
                print(f"Error checking table: {e}")
                return False
        else:
            print("No database connection")
            return False

    def get_all_tables(self):
        """
        إرجاع قائمة بأسماء كل الجداول في قاعدة البيانات.
        """
        if self.cur:
            try:
                self.cur.execute("SHOW TABLES")
                result = self.cur.fetchall()
                # استخراج الأسماء فقط
                tables = [list(row.values())[0] for row in result]
                return tables
            except pymysql.MySQLError as e:
                print(f"Error listing tables: {e}")
                return None
        else:
            print("No database connection")
            return None


# =================================================================================================
# مثال للتجربة (Test Block)
# =================================================================================================

# if __name__ == "__main__":
#     # هذا الجزء يعمل فقط عند تشغيل الملف مباشرة للتجربة
#     with MySQLManager(user="root", password="") as db:
        
#         # 1. إنشاء جدول
#         create_sql = """
#         CREATE TABLE IF NOT EXISTS test_users (
#             id INT PRIMARY KEY AUTO_INCREMENT,
#             name VARCHAR(50),
#             role VARCHAR(20)
#         );
#         """
#         db.execute_ddl(create_sql)

#         # 2. إضافة مستخدم
#         db.execute_update("INSERT INTO test_users (name, role) VALUES (%s, %s)", ("TestUser", "Admin"))

#         # 3. عرض النتائج
#         users = db.fetch_all("SELECT * FROM test_users")
#         print("Users Found:", users)




