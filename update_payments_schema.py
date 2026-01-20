from mysql_manager import MySQLManager

def update_schema():
    print("Updating database schema for payments...")
    try:
        with MySQLManager() as db:
            # Check for paid_amount column
            print("Checking for 'paid_amount' column in 'enrollments'...")
            result = db.fetch_one("SHOW COLUMNS FROM enrollments LIKE 'paid_amount'")
            
            if result:
                print("Column 'paid_amount' already exists.")
            else:
                print("Adding 'paid_amount' column to enrollments table...")
                db.execute_ddl("ALTER TABLE enrollments ADD COLUMN paid_amount DECIMAL(10, 2) DEFAULT 0.00")
                print("Column 'paid_amount' added.")

    except Exception as e:
        print(f"Error updating schema: {e}")

if __name__ == "__main__":
    update_schema()
