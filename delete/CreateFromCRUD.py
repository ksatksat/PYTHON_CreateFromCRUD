import sqlite3
import os

def create_connection(db_file):
    conn = sqlite3.connect(db_file)
    return conn

def create_table(conn):
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   name TEXT NOT NULL,
                   email TEXT NOT NULL UNIQUE);
                   ''')
    conn.commit()

def create_user(conn, name, email):
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO users (name, email) VALUES (?, ?)',
        (name, email)
    )
    conn.commit()
    return cursor.lastrowid

def list_users(conn):
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, email FROM users')
    return cursor.fetchall()

def main():
    database = os.path.join(os.path.dirname(__file__), 'example.db')
    conn = create_connection(database)
    create_table(conn)
    while True:
        print("\nOptions:")
        print("1. Add user")
        print("2. List users")
        print("3. Exit")
        choice = input("Select an option: (1,2,3)")
        if choice == '1':
            name = input("Enter name: ")
            email = input("Enter email: ")
            try:
                user_id = create_user(conn, name, email)
                print(f"User created with id {user_id}")
            except sqlite3.IntegrityError:
                print("Error: Email must be unique.")
        elif choice == '2':
            users = list_users(conn)
            if users:
                print("\nUsers: ")
                for u in users:
                    print(f"{u[0]}: {u[1]} ({u[2]})")
            else:
                print("No users found.")
        elif choice == '3':
            print("Exiting...")
            break
        else:
            print("Invalid choice. Please select 1, 2 or 3.")
    conn.close()
    
if __name__ == '__main__':
    main()