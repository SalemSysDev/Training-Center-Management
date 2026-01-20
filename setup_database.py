from mysql_manager import MySQLManager
from utils import hash_password

def setup_database():
    # اسم قاعدة البيانات
    db_name = "training_center_db"

    # الاتصال بالسيرفر (سيتم إنشاء القاعدة تلقائياً بفضل الكلاس المطور)
    with MySQLManager(user="root", password="", database=db_name) as db:
        print(f"--- Starting Database Setup for '{db_name}' ---")

        # 1. جدول المستخدمين (Users) - للمدراء والمدربين للدخول للنظام
        # Role: 'مسؤول', 'موظف', 'مدرب'
        users_table = """
        CREATE TABLE IF NOT EXISTS users (
            id INT PRIMARY KEY AUTO_INCREMENT,
            username VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            full_name VARCHAR(100),
            role VARCHAR(20) DEFAULT 'مستخدم',
            status VARCHAR(20) DEFAULT 'active', -- active, inactive
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        # إعادة إنشاء الجدول لتطبيق التغييرات (بما أن البيانات محذوفة)
        try:
            db.execute_ddl("DROP TABLE IF EXISTS users")
        except:
            pass

        db.execute_ddl(users_table)
        print("Checked/Created 'users' table.")

        # إضافة مستخدم افتراضي (Admin) إذا لم يكن موجوداً
        admin_check = db.fetch_all("SELECT * FROM users WHERE username = %s", ("Salem",))
        if not admin_check:
            # تشفير كلمة المرور قبل الحفظ
            hashed_pw = hash_password("2012003")
            db.execute_update(
                "INSERT INTO users (username, password, full_name, role) VALUES (%s, %s, %s, %s)",
                ("Salem", hashed_pw, "System Administrator", "مدير")
            )
            print("Default admin user created (Salem/2012003) - Role: مدير")

        # 2. جدول المدربين (Trainers)
        trainers_table = """
        CREATE TABLE IF NOT EXISTS trainers (
            id INT PRIMARY KEY AUTO_INCREMENT,
            name VARCHAR(100) NOT NULL,
            phone VARCHAR(20),
            email VARCHAR(100),
            specialization VARCHAR(100),
            gender VARCHAR(10), -- ذكر/أنثى
            bio TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        db.execute_ddl(trainers_table)
        print("Checked/Created 'trainers' table.")

        # 3. جدول الدورات (Courses)
        courses_table = """
        CREATE TABLE IF NOT EXISTS courses (
            id INT PRIMARY KEY AUTO_INCREMENT,
            course_name VARCHAR(150) NOT NULL,
            description TEXT,
            start_date DATE,
            end_date DATE,
            price DECIMAL(10, 2) DEFAULT 0.00,
            capacity INT DEFAULT 20,
            status VARCHAR(20) DEFAULT 'open', -- open, closed, finished
            gender_limit VARCHAR(20) DEFAULT 'مختلطة', -- مختلطة, ذكور فقط, إناث فقط
            trainer_id INT,
            FOREIGN KEY (trainer_id) REFERENCES trainers(id) ON DELETE SET NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        db.execute_ddl(courses_table)
        print("Checked/Created 'courses' table.")

        # 4. جدول الطلاب (Students)
        students_table = """
        CREATE TABLE IF NOT EXISTS students (
            id INT PRIMARY KEY AUTO_INCREMENT,
            name VARCHAR(100) NOT NULL,
            phone VARCHAR(20),
            email VARCHAR(100),
            national_id VARCHAR(20) UNIQUE,
            address VARCHAR(255),
            gender VARCHAR(10), -- ذكر/أنثى
            birth_date DATE, -- تاريخ الميلاد
            interest VARCHAR(100), -- المؤهل العلمي
            registration_date DATE DEFAULT (CURRENT_DATE)
        );
        """
        # # بما أن المستخدم حذف البيانات، سنقوم بحذف الجدول القديم وإعادة إنشائه لضمان التحديث
        # try:
        #     db.execute_ddl("DROP TABLE IF EXISTS students") # تحذير: هذا يحذف البيانات!
        # except:
        #     pass
            
        db.execute_ddl(students_table)
        print("Checked/Created 'students' table with new fields.")

        # 5. جدول التسجيلات (Enrollments)
        # يربط الطالب بالدورة
        enrollments_table = """
        CREATE TABLE IF NOT EXISTS enrollments (
            id INT PRIMARY KEY AUTO_INCREMENT,
            student_id INT NOT NULL,
            course_id INT NOT NULL,
            enrollment_date DATE DEFAULT (CURRENT_DATE),
            status VARCHAR(20) DEFAULT 'active', -- active, completed, dropped/withdrawn
            payment_status VARCHAR(20) DEFAULT 'unpaid', -- paid, unpaid, partial
            paid_amount DECIMAL(10, 2) DEFAULT 0.00,
            practical_score FLOAT DEFAULT 0.0,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
            FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
        );
        """
        db.execute_ddl(enrollments_table)
        print("Checked/Created 'enrollments' table.")

        # 6. جدول الحضور (Attendance)
        attendance_table = """
        CREATE TABLE IF NOT EXISTS attendance (
            id INT PRIMARY KEY AUTO_INCREMENT,
            enrollment_id INT NOT NULL,
            date DATE NOT NULL,
            status VARCHAR(10) DEFAULT 'present', -- present, absent, late, excused
            notes VARCHAR(255),
            FOREIGN KEY (enrollment_id) REFERENCES enrollments(id) ON DELETE CASCADE
        );
        """
        db.execute_ddl(attendance_table)
        print("Checked/Created 'attendance' table.")

        # 7. جدول التقييمات (Evaluations)
        evaluations_table = """
        CREATE TABLE IF NOT EXISTS evaluations (
            id INT PRIMARY KEY AUTO_INCREMENT,
            student_id INT NOT NULL,
            course_id INT NOT NULL,
            rating INT CHECK (rating >= 1 AND rating <= 5),
            comment TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
            FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
        );
        """
        db.execute_ddl(evaluations_table)
        print("Checked/Created 'evaluations' table.")

        print("--- Database Setup Completed Successfully ---")

if __name__ == "__main__":
    setup_database()
