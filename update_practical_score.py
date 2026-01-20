from mysql_manager import MySQLManager

def migrate_practical_score():
    with MySQLManager() as db:
        print("Migrating practical_score to enrollments...")
        
        # إضافة عمود الدرجة العملية
        try:
            db.execute_ddl("ALTER TABLE enrollments ADD COLUMN practical_score DECIMAL(5, 2) DEFAULT 0.00")
            print("Added practical_score column.")
        except Exception as e:
            print(f"Skipped practical_score (maybe exists): {e}")

if __name__ == "__main__":
    migrate_practical_score()
