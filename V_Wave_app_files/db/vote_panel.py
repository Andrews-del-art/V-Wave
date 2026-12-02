import sqlite3

con = sqlite3.connect('V_Wave database.db')
con.execute('''PRAGMA foreign_keys = ON;''')
cursor = con.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS voters (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    password INTEGER NOT NULL
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS votes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    voter_id INTEGER,
    candidate_id INTEGER,
    category_id INTEGER,
    FOREIGN KEY (voter_id) REFERENCES voters(id),
    FOREIGN KEY (candidate_id) REFERENCES candidates(id),
    FOREIGN KEY (category_id) REFERENCES categories(id)
)
''')



def add_voters():
    username = input('Enter username: ')
    password = int(input('Set password: '))

    try:
        cursor.execute('INSERT INTO voters (username, password) VALUES (?, ?)',(username, password))
        con.commit()
        cursor.execute('SELECT id FROM voters WHERE username = ?',(username,))
        id = cursor.fetchone()
        print(f'Your voter id is {id}')
        print("Sign up successfully")
    except sqlite3.IntegrityError:
        print('Already signed up')

def verify_voter():
    username = input('Username: ')
    password = int(input('Password: '))

    cursor.execute("SELECT * FROM voters WHERE username = ? AND password = ? ", (username, password,))
    if cursor.fetchone():
        print("Verified successfully")
    else:
        print('Wrong Username or password!')

def voting_table():
    verify_voter()
    voter_id = input("Enter your voter ID: ")
    
    cursor.execute("SELECT * FROM categories")
    categories = cursor.fetchall()
    
    if not categories:
        print("No categories available for voting.")
        return

    print("\nAvailable Categories:")
    for cat in categories:
        print(f"{cat[0]} - {cat[1]}")

    category_id = input("\nEnter the ID of the category you want to vote in: ")


    cursor.execute("SELECT * FROM votes WHERE voter_id = ? AND category_id = ?", (voter_id, category_id))
    existing_vote = cursor.fetchone()

    if existing_vote:
        print("Error: You have already voted in this category.")
        return

    cursor.execute("SELECT * FROM candidates WHERE category_id = ?", (category_id,))
    candidates = cursor.fetchall()

    if not candidates:
        print("No candidates found in this category.")
        return

    print("\nAvailable Candidates:")
    for candidate in candidates:
        print(f"{candidate[0]} - {candidate[1]}")

    candidate_id = input("\nEnter the ID of the candidate you want to vote for: ")

    try:
        cursor.execute("INSERT INTO votes (voter_id, candidate_id, category_id) VALUES (?, ?, ?)",
                       (voter_id, candidate_id, category_id))
        con.commit()
        print("Vote cast successfully!")
    except sqlite3.IntegrityError:
        print("Error: Vote could not be cast.")



while True:
    print("\nVoter Panel")
    print("1. Vote")
    print("2. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        voting_table()
    elif choice == "2":
        print("Exiting...")
        break
    else:
        print("Invalid choice. Please try again.")


con.commit()