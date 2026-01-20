from mysql_manager import MySQLManager

def reset():
    with MySQLManager(database="training_center_db") as db:
        print("Dropping dependent tables...")
        db.execute_ddl("DROP TABLE IF EXISTS evaluations")
        db.execute_ddl("DROP TABLE IF EXISTS attendance")
        db.execute_ddl("DROP TABLE IF EXISTS enrollments")
        
        print("Dropping courses table...")
        db.execute_ddl("DROP TABLE IF EXISTS courses")
        
        print("Dropping students table...")
        db.execute_ddl("DROP TABLE IF EXISTS students")
        
        print("Dropping trainers table...")
        db.execute_ddl("DROP TABLE IF EXISTS trainers")
        
        print("Dropping users table...")
        db.execute_ddl("DROP TABLE IF EXISTS users")
        
        print("Done.")

if __name__ == "__main__":
    reset()
