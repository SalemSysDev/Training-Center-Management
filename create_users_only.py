from mysql_manager import MySQLManager
from utils import hash_password

def create_users_only():
    # اسم قاعدة البيانات
    db_name = "training_center_db"

    # الاتصال بالسيرفر
    with MySQLManager(user="root", password="", database=db_name) as db:
        print(f"--- Creating 'users' table only ---")

        # 1. جدول المستخدمين (Users)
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
        
        # حذف الجدول القديم إذا وجد لضمان إنشائه من جديد
        try:
            db.execute_ddl("DROP TABLE IF EXISTS users")
        except Exception as e:
            print(f"Warning dropping table: {e}")

        # إنشاء الجدول
        db.execute_ddl(users_table)
        print("Table 'users' created successfully.")

        # إضافة مستخدم افتراضي (Admin)
        # بما أننا حذفنا الجدول، فلا داعي للتحقق، لكن سنبقيه للأمان
        hashed_pw = hash_password("2012003")
        db.execute_update(
            "INSERT INTO users (username, password, full_name, role) VALUES (%s, %s, %s, %s)",
            ("Salem", hashed_pw, "System Administrator", "مدير")
        )
        print("Default admin user created (Salem/2012003) - Role: مدير")

if __name__ == "__main__":
    create_users_only()
