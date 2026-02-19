"""
Simple database viewer for THE EYE project
Run: python view_database.py
"""
import sqlite3

DB_NAME = "eye.db"

def view_tables():
    """Show all tables in the database."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    print("=" * 50)
    print("TABLES IN DATABASE:")
    print("=" * 50)
    for table in tables:
        print(f"  - {table[0]}")
    print()
    
    conn.close()

def view_table_data(table_name):
    """Show all data in a specific table."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        cursor.execute(f"SELECT * FROM {table_name}")
        rows = cursor.fetchall()
        
        # Get column names
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = [info[1] for info in cursor.fetchall()]
        
        print(f"=" * 50)
        print(f"TABLE: {table_name}")
        print("=" * 50)
        print(f"Columns: {columns}")
        print(f"Rows: {len(rows)}")
        print("-" * 50)
        
        if rows:
            for row in rows:
                print(row)
        else:
            print("(No data)")
        print()
        
    except sqlite3.OperationalError as e:
        print(f"Error: {e}")
    
    conn.close()

def main():
    """Main menu to view database."""
    view_tables()
    
    print("Available tables to view:")
    print("  1. cameras")
    print("  2. products")
    print("  3. managers")
    print("  4. alerts")
    print("  5. All tables")
    print("  6. Exit")
    print()
    
    choice = input("Enter choice (1-6): ")
    
    if choice == "1":
        view_table_data("cameras")
    elif choice == "2":
        view_table_data("products")
    elif choice == "3":
        view_table_data("managers")
    elif choice == "4":
        view_table_data("alerts")
    elif choice == "5":
        view_table_data("cameras")
        view_table_data("products")
        view_table_data("managers")
        view_table_data("alerts")
    else:
        print("Goodbye!")

if __name__ == "__main__":
    main()
