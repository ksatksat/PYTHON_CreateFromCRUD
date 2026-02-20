'''Brings in Python’s built‑in SQLite driver so you can 
open a SQLite database file and execute SQL statements against it.'''
import sqlite3
'''Gives you access to operating‑system utilities (here we’ll 
use it to build a file path that’s relative to your script’s location).'''
import os
'''Declares a function named create_connection that takes one 
argument, db_file, which should be a filesystem path (string).'''
def create_connection(db_file):
    '''Opens (or creates, if it doesn’t exist) a SQLite database 
    at the path db_file and returns a Connection object. 
    Under the hood, this also locks the file to avoid concurrent writes.'''
    conn = sqlite3.connect(db_file)
    '''Hands that Connection object back to the caller so 
    they can issue SQL commands against it.'''
    return conn
'''Declares a function to ensure our users table exists; 
it expects the Connection object from above.'''
def create_table(conn):
    '''Every Connection uses a “cursor” as the handle 
    for executing SQL and fetching results.'''
    cursor = conn.cursor()
    '''Runs a SQL statement. Here, you’re creating a table 
    named users if it isn’t already present.'''
    '''id INTEGER PRIMARY KEY AUTOINCREMENT: 
    a unique integer key that increments automatically.'''
    '''name TEXT NOT NULL: a text column that 
    must have a value.'''
    '''email TEXT NOT NULL UNIQUE: a text column 
    that must have a value and be unique across rows.'''
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   name TEXT NOT  NULL,
                   email TEXT NOT NULL UNIQUE
                   );
                   ''')
    '''Persists any changes made in the transaction 
    (i.e. creating the table) to disk. Without this, 
    the new table wouldn’t actually be saved.'''
    conn.commit()
'''Defines a function to add a new user record, 
taking the database Connection, plus the user’s name and email.'''
def create_user(conn, name, email):
    '''Gets a fresh cursor for this operation.'''
    cursor = conn.cursor()
    '''Uses a parameterized SQL INSERT statement to add a new row. 
    The ? placeholders protect against SQL injection. 
    The tuple (name, email) supplies the actual values.'''
    cursor.execute(
        'INSERT INTO users (name, email) VALUES (?, ?)',
        (name, email)
    )
    '''Saves this new row to the database.'''
    conn.commit()
    '''After an INSERT, lastrowid gives you the id of the 
    newly created user, so the caller can know which record was just added.'''
    return cursor.lastrowid
'''Declares a function to fetch all user records.'''
def list_users(conn):
    '''(typo) cursor = conn.cusrsor()
Bug: should be conn.cursor(). As written, Python will 
raise an AttributeError because Connection has no attribute cusrsor.'''
    cursor = conn.cursor()
    '''Runs a SQL SELECT to pull every row’s id, name, and email.'''
    cursor.execute('SELECT id, name, email FROM users')
    '''Returns a list of tuples, each tuple representing 
    one row (e.g. [(1, "Alice", "a@x.com"), (2, "Bob", "b@y.com"), …]).'''
    return cursor.fetchall()
'''Defines your script’s main entry point.'''
def main():
    '''__file__ is the path to the current script.'''
    '''os.path.dirname(__file__) is the folder containing it.'''
    '''os.path.join(...) builds a cross‑platform 
    path to example.db in that same folder.'''
    database = os.path.join(os.path.dirname(__file__), 'example.db')
    '''Opens (or creates) the SQLite file at example.db.'''
    conn = create_connection(database)
    '''Ensures the users table exists before we try to INSERT anything into it.'''
    create_table(conn)
    '''Starts an infinite loop; we’ll break out 
    of it only when the user selects “Exit.”'''
    while True:
        print("\nOptions:")
        print("1. Add user")
        print("2. List users")
        print("3. Exit")
        choice = input("Select an option: ")
        '''“Add user” branch.'''
        if choice == '1':
            '''Prompts for the new user’s name and email.'''
            name = input("Enter name: ")
            email = input("Enter email: ")
            '''Wraps the insert in a try/except so that if the 
            email already exists (violating the UNIQUE constraint), 
            you catch the exception and print a friendly error instead of crashing.'''
            try:
                user_id = create_user(conn, name, email)
                print(f"User created with id {user_id}")
            except sqlite3.IntegrityError:
                print("Error: Email must be unique.")
                '''“List users” branch.'''
        elif choice == '2':
            '''Calls your fetch function; note that because of the 
            typo in list_users you’ll never actually 
            reach here without first fixing that bug.'''
            users = list_users(conn)
            '''If the list is non‑empty, iterate and print each user in the format:'''
            '''1: Alice (alice@example.com)'''
            if users:
                print("\nUsers:")
                for u in users:
                    print(f"{u[0]}: {u[1]} ({u[2]})")
            else:
                print("No users found.")
                '''“Exit” branch—prints a message and 
                uses break to escape the while True loop.'''
        elif choice == '3':
            print("Exiting...")
            break
        else:#Catches any other input and prompts the user to pick a valid option.
            print("Invalid choice. Please select 1, 2, or 3.")
        '''Bug #2: There is no clone() method on a SQLite Connection. 
        You probably meant conn.close() to properly shut the database file.'''
    conn.close()
    '''Standard Python idiom that invokes your main() function 
    only when the script is run directly (not if it’s imported as a module).'''
if __name__ == "__main__":
    main()
