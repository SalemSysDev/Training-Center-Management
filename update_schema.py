from mysql_manager import MySQLManager

def update_schema():
    print("Updating database schema...")
    try:
        with MySQLManager() as db:
            # Check if column exists using SHOW COLUMNS
            print("Checking for 'gender_limit' column...")
            result = db.fetch_one("SHOW COLUMNS FROM courses LIKE 'gender_limit'")
            
            if result:
                print("Column 'gender_limit' already exists.")
            else:
                # If result is None, column doesn't exist
                print("Adding 'gender_limit' column to courses table...")
                db.execute_ddl("ALTER TABLE courses ADD COLUMN gender_limit VARCHAR(20) DEFAULT 'مختلطة'")
                print("Column added successfully.")

    except Exception as e:
        print(f"Error updating schema: {e}")

if __name__ == "__main__":
    update_schema()
