import sqlite3

con = sqlite3.connect('V_Wave database.db')
con.execute('''PRAGMA foreign_keys = ON;''')
cursor = con.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS candidates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    age TEXT,
    motto TEXT,
    hometown TEXT,
    residence TEXT,
    aim TEXT,
    image TEXT,
    logo TEXT,        
    category_id INTEGER,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
)
''')



def add_category():
    category_name = input('Enter category name : ')
    try:
        cursor.execute("INSERT INTO categories (name) VALUES (?)", (category_name,))
        con.commit()
        print(f"Category '{category_name}' added successfully!")
    except sqlite3.IntegrityError:
        print("Error: Category name must be unique.")


def add_candidate():
    cursor.execute("SELECT * FROM categories")
    categories = cursor.fetchall()

    if not categories:
        print("No categories found. Please add a category first.")
        return

    print("\nAvailable Categories:")
    for cat in categories:
        print(f"{cat[0]} - {cat[1]}") 

    category_id = input("\nEnter the ID of the category for the candidate: ")
    name = input("Enter candidate name: ")
    age = input("Enter candidate age: ")
    hometown = input("Enter candidate hometown: ")
    residence = input("Enter candidate residence: ")
    aim = input("Enter candidate aim: ")
    motto = input("Enter candidate motto: ")
    image = input("Enter candidate image: ")
    logo = input("Enter candidate logo: ")

    try:
        cursor.execute("INSERT INTO candidates (name, age, hometown ,residence ,aim ,motto ,image , logo, category_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", 
                       (name, age, hometown ,residence ,aim ,motto ,image , logo, category_id))
        con.commit()
        print(f"Candidate '{name}' added successfully!")
    except sqlite3.IntegrityError:
        print("Error: Something went wrong while adding the candidate.")

def check_column_exists(table_name, column_name):

    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = cursor.fetchall()


    for column in columns:
        if column[1] == column_name:  
            return True
    return False

def delete_category():

    if not check_column_exists('categories', 'name'):
        print("Error: The 'name' column does not exist in the 'categories' table.")
        return

    cursor.execute('SELECT * FROM categories')
    list_of_categories = cursor.fetchall()
    for cat in list_of_categories:
        print(f'{cat[0]} - {cat[1]}')

    category_id = input('Enter category ID to delete: ')
    
    cursor.execute("SELECT * FROM categories WHERE id=?", (category_id,))
    category = cursor.fetchone()

    if category is None:
        print(f"Category with ID {category_id} not found.")
        return
    

    confirm = input(f"Are you sure you want to delete category {category_id} - {category[1]}? (y/n): ")
    if confirm.lower() == 'y':
        cursor.execute("DELETE FROM categories WHERE id=?", (category_id,))
        con.commit()
        print(f"Category with ID {category_id} deleted successfully!")
    else:
        print("Category deletion canceled.")


def check_column_exists(table_name, column_name):
    
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = cursor.fetchall()

    
    for column in columns:
        if column[1] == column_name:  
            return True
    return False

def delete_candidate():

    if not check_column_exists('candidates', 'name'):
        print("Error: The 'name' column does not exist in the 'candidates' table.")
        return


    name = input("Enter candidate name to delete: ")


    cursor.execute("SELECT * FROM candidates WHERE name=?", (name,))
    candidate = cursor.fetchone()

    if candidate is None:
        print(f"Error: Candidate with name '{name}' not found.")
        return


    confirm = input(f"Are you sure you want to delete candidate '{name}'? (y/n): ")
    if confirm.lower() == 'y':
        cursor.execute("DELETE FROM candidates WHERE name=?", (name,))
        con.commit()
        print(f"Candidate '{name}' deleted successfully!")
    else:
        print("Candidate deletion canceled.")


def edit_candidate():
    cursor.execute("SELECT * FROM candidates")
    candidates = cursor.fetchall()

    if not candidates:
        print("No candidates found. Please add a candidate first.")
        return

    print("\nAvailable Candidates:")
    for cand in candidates:
        print(f"{cand[0]} - {cand[1]} - {cand[2]} - {cand[3]} - {cand[4]} - {cand[5]} - {cand[6]} - {cand[7]} - {cand[8]} (Category ID: {cand[9]})")

    
    candidate_id = input("\nEnter the ID of the candidate you want to edit: ")


    cursor.execute("SELECT * FROM candidates WHERE id=?", (candidate_id,))
    candidate = cursor.fetchone()
    
    if not candidate:
        print("Error: Candidate not found.")
        return

    print("\nWhat do you want to edit?")
    print("1. Name")
    print("2. Age")
    print("3. Hometown")
    print("4. Residence")
    print("5. Aim")
    print("6. Motto")
    print("7. Image")
    print("8. Logo")
    print("9. Category")
    
    choice = input("Enter your choice: ")

    if choice == "1":
        new_name = input("Enter new name: ")
        cursor.execute("UPDATE candidates SET name=? WHERE id=?", (new_name, candidate_id))
    elif choice == "2":
        new_age = input("Enter new age: ")
        cursor.execute("UPDATE candidates SET age=? WHERE id=?", (new_age, candidate_id))
    elif choice == "3":
        new_hometown = input("Enter new hometown: ")
        cursor.execute("UPDATE candidates SET hometown=? WHERE id=?", (new_hometown, candidate_id))
    elif choice == "4":
        new_residence = input("Enter new residence: ")
        cursor.execute("UPDATE candidates SET residence =? WHERE id=?", (new_residence, candidate_id))
    elif choice == "5":
        new_aim = input("Enter new aim: ")
        cursor.execute("UPDATE candidates SET aim =? WHERE id=?", (new_aim, candidate_id))  
    elif choice == "6":
        new_motto = input("Enter new motto: ")
        cursor.execute("UPDATE candidates SET motto =? WHERE id=?", (new_motto, candidate_id))  
    elif choice == "7":
        new_image = input("Enter new image: ")
        cursor.execute("UPDATE candidates SET image =? WHERE id=?", (new_image, candidate_id))  
    elif choice == "8":
        new_logo = input("Enter new logo: ")
        cursor.execute("UPDATE candidates SET logo =? WHERE id=?", (new_logo, candidate_id)) 
    elif choice == "9":
        cursor.execute("SELECT * FROM categories")
        categories = cursor.fetchall()

        if not categories:
            print("No categories found. Please add a category first.")
            return

        print("\nAvailable Categories:")
        for cat in categories:
            print(f"{cat[0]} - {cat[1]}")

        new_category_id = input("\nEnter new category ID: ")
        cursor.execute("UPDATE candidates SET category_id=? WHERE id=?", (new_category_id, candidate_id))
    else:
        print("Invalid choice.")

    con.commit()
    print("Candidate updated successfully!")

def edit_category():

    cursor.execute("SELECT * FROM categories")
    categories = cursor.fetchall()

    if not categories:
        print("No categories found. Please add a category first.")
        return

    print("\nAvailable Categories:")
    for cat in categories:
        print(f"{cat[0]} - {cat[1]}")


    category_id = input("\nEnter the ID of the category you want to edit: ")

    cursor.execute("SELECT * FROM categories WHERE id=?", (category_id,))
    category = cursor.fetchone()
    
    if not category:
        print("Error: Category not found.")
        return

    new_name = input("Enter new category name: ")
    cursor.execute("UPDATE categories SET name=? WHERE id=?", (new_name, category_id))
    
    con.commit()
    print("Category updated successfully!")


def count_votes():
    cursor.execute('''
        SELECT candidates.name, categories.name, COALESCE(COUNT(votes.id), 0) AS vote_count
        FROM candidates
        JOIN categories ON candidates.category_id = categories.id
        LEFT JOIN votes ON votes.candidate_id = candidates.id
        GROUP BY candidates.id, categories.id
        ORDER BY categories.name, vote_count DESC
    ''')

    results = cursor.fetchall()

    if not results:
        print("No votes have been cast yet.")
        return

    print("\nVoting Results:")
    current_category = None

    for candidate_name, category_name, vote_count in results:
        if category_name != current_category:
            print(f"\nCategory: {category_name}")
            current_category = category_name

        print(f"{candidate_name}: {vote_count} votes")

    
while True:
    print("\nAdmin Panel")
    print("1. Add Category")
    print("2. Add Candidate")
    print("3. Delete Category")
    print("4. Delete Candidate")
    print("5. Edit Category")
    print("6. Edit Candidate")
    print("7. See results")
    print("8. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        add_category()
    elif choice == "2":
        add_candidate()
    elif choice == "3":
        delete_category()
    elif choice == "4":
        delete_candidate()
    elif choice == "5":
        edit_category()
    elif choice == "6":
        edit_candidate()
    elif choice == "7":
        count_votes()
    elif choice == "8":
        break
    else:
        print("Invalid choice. Please try again.")


con.close()
