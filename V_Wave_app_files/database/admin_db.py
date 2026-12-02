import sqlite3
import os

class manage_database():
    def __init__(self,db_name,launched = None):
        r_db_name =  db_name.lower().replace(" ","_") if not os.path.exists(db_name) else db_name
        self.db_name = (f'V_Wave_{r_db_name}')
        self.db_path = db_name if os.path.exists(db_name) else (f'database/{self.db_name}_database.db')
        self.con = sqlite3.connect(self.db_path)
        self.con.execute('''PRAGMA foreign_keys = ON;''')
        self.cursor = self.con.cursor()        
        self.cat_table_name = 'Categories'
        self.cand_table_name = 'Candidates'
        self.create_tables()
        
    def create_tables(self):
        self.cursor.execute(f'''
        CREATE TABLE IF NOT EXISTS {self.cat_table_name} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cat_name TEXT UNIQUE NOT NULL
        )
        ''')

        self.cursor.execute(f'''
        CREATE TABLE IF NOT EXISTS {self.cand_table_name} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cand_name TEXT NOT NULL UNIQUE,
            age INTEGER,
            grade TEXT,            
            hometown TEXT,
            residence TEXT,
            motto TEXT,
            aim TEXT,
            image TEXT,   
            rfid_number TEXT,    
            category_name TEXT,
            FOREIGN KEY (category_name) REFERENCES {self.cat_table_name}(cat_name) ON DELETE CASCADE
        )
        ''')
    def add_category(self,category_name):
        try:
            self.cursor.execute(f"INSERT INTO {self.cat_table_name} (cat_name) VALUES (?)", (category_name,))
            self.con.commit()
            print(f"Category '{category_name}' added successfully!")
        except sqlite3.IntegrityError:
            print("Error: Category name must be unique.")
            
            
    def add_candidate(self,name,age, grade,hometown,residence,aim,motto,image,rfid,category_name):
        
        try:
            self.cursor.execute(f"INSERT INTO {self.cand_table_name} (cand_name, age, grade, hometown ,residence ,aim ,motto ,image , rfid_number, category_name) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", 
                            (name, age, grade, hometown ,residence ,aim ,motto ,image , rfid, category_name))
            self.con.commit()
            print(f"Candidate '{name}' added successfully!")
            return f"{name}' added successfully!"
        except sqlite3.IntegrityError:
            print(f"Error: Candidate with name : {name} already exists")
            return 'duplicate_error'
        except sqlite3.Error as e:
            return e
            
    
    def show_info(self,target_column,bait_column,bait_value):
        try:
            query = f"SELECT {target_column} FROM {self.cand_table_name} WHERE {bait_column} = ?"
            self.cursor.execute(query,(bait_value,))
            
            results = self.cursor.fetchall()
            if results:            
                return results[0][0]
            else:
                return None
        except sqlite3.Error as e:
            return e
            
            
    def delete_category(self,category_name):
        query = f'DELETE FROM {self.cat_table_name} WHERE cat_name = ?'
        self.cursor.execute(query,(category_name,))
        self.con.commit()
        print(f'{category_name} deleted successfully...')
        
    def delete_candidate(self,candidate_name):
        query = f'DELETE FROM {self.cand_table_name} WHERE cand_name = ? '#AND id = ?'
        self.cursor.execute(query,(candidate_name,))
        self.con.commit()
        print(f'{candidate_name} deleted successfully...')
        self.cursor.execute(f"SELECT * FROM {self.cand_table_name} WHERE cand_name = ?", (candidate_name,))
        remaining = self.cursor.fetchall()
        
        if not remaining:
            print(f"✅ Candidate '{candidate_name}' deleted successfully!")
        else:
            print(f"⚠️ Candidate '{candidate_name}' was NOT deleted. Check constraints.")
            
    def categorize_candidates(self,category):
        self.cursor.execute(f'SELECT * FROM {self.cand_table_name} WHERE category_name = ?',(category,))
        nominees = self.cursor.fetchall()
        output = []
        return nominees
        '''for nominee in nominees:
            output.append(nominee)
        return output'''

    def edit_category_name(self, old_name, new_name):
        try:
            self.con.execute("BEGIN")
            query = f'UPDATE {self.cat_table_name} SET cat_name = ? WHERE cat_name = ?'
            query2 = f'UPDATE {self.cand_table_name} SET category_name = ? WHERE category_name = ?'
            self.cursor.execute(query2, (new_name,old_name))
            self.cursor.execute(query, (new_name, old_name))
            self.con.commit()
            print(f"Category '{old_name}' renamed to '{new_name}'")
        except sqlite3.IntegrityError:
            print(f"Error: Category name '{new_name}' already exists.")
            self.con.rollback()
        except sqlite3.Error as e:
            print(f"An error occurred: {e}")
            self.con.rollback()

    def check_cat_existence(self,info):
        self.cursor.execute(f"SELECT cat_name FROM {self.cat_table_name}")
        result = self.cursor.fetchall()
        for i in result:
            if i[0].lower() == info.lower():
                return True
        return False
    
    def check_cand_existence(self,column,info):
        self.cursor.execute(f"SELECT {column} FROM {self.cand_table_name}")
        result = self.cursor.fetchall()
        for i in result:
            if i[0].lower() == info.lower():
                return True
        return False

    def prepare_launch(self):
        self.cursor.execute(f"SELECT * FROM {self.cat_table_name}")
        cat_output = self.cursor.fetchall()
        self.cursor.execute(f"SELECT * FROM {self.cand_table_name}")
        cand_output = self.cursor.fetchall()
        if cat_output and cand_output:
            return True
        return False
    
    def edit_candidate_specific_detail(self, candidate_name,candidate_id,column,new_detail):
        query = f'UPDATE {self.cand_table_name} SET {column} = ? WHERE cand_name = ? AND id = ?'
        self.cursor.execute(query,(new_detail,candidate_name,candidate_id))
        self.con.commit()
        
    def fetch_all_categories(self):
        query = f'SELECT * FROM {self.cat_table_name}'
        self.cursor.execute(query)
        return [row[1] for row in self.cursor.fetchall()]
    
    def edit_candidate_all(self, old_name, new_name, age, grade, hometown, residence, aim, motto, image, rfid, category_name):
        query = f'''
        UPDATE {self.cand_table_name} 
        SET cand_name = ?, age = ?, grade = ?, hometown = ?, residence = ?, aim = ?, motto = ?, image = ?, rfid_number = ?, category_name = ? 
        WHERE cand_name = ?
        '''
        self.cursor.execute(query, (new_name, age, grade, hometown, residence, aim, motto, image, rfid, category_name, old_name))
        self.con.commit()
        print(f"✅ Candidate '{old_name}' updated successfully to '{new_name}'")

    def get_candidate_details(self, candidate_name):#,candidate_id):
        try:
            query = f"SELECT * FROM {self.cand_table_name} WHERE cand_name = ?"# AND id = ?"
            self.cursor.execute(query, (candidate_name,))#,candidate_id,))
            result = self.cursor.fetchone()

            if result:
                columns = ["ID", "Name", "Grade", "Age", "Motto", "Hometown", "Residence", "Aim", "Image", "rfid", "Category"]
                candidate_info = dict(zip(columns, result))

                # Display formatted output without quotes
                for key, value in candidate_info.items():
                    print(f"{key}: {value}")

                return candidate_info  # Returning data if needed elsewhere
            else:
                print(f"Candidate {candidate_name} not found.")
                return None

        except sqlite3.Error as e:
            print(f"An error occurred: {e}")
            return None

if __name__ == '__main__':

    command = input('Enter database name : ')
    db = manage_database(command)
    while command != 'end':
        command = input('Enter command : ')

        if command.lower() == 'category':
            cat_name = input('Enter category name : ')
            db.add_category(cat_name)
        
        elif command.lower() == 'del_cand':
            nominee_name = input('Enter the name of nominee to delete : ')
            db.delete_candidate(nominee_name)

        elif command.lower() == 'fetch_cat':
            print(db.fetch_all_categories())
        
        elif command.lower() == 'del_cat':
            name = input('Enter name of candidate to delete : ')
            db.delete_candidate(name)
        
        elif command.lower() == 'show_info':
            bait_col = input('what info do you have (eg: age or name) : ')
            target_col = input('What info do you wanna get?? : ')
            bait_val = input(f'Enter the {bait_col} : ')
            result = db.show_info(target_col,bait_col,bait_val)
            print(result)

        elif command.lower() == 'all cand info':
            nom_name = input('Enter name of candidate : ')
            db.get_candidate_details(nom_name)
        elif command.lower() == 'nominee' or command == 'candidate':
            cand_name = input('Enter candidate name : ')        
            if not db.check_cand_existence('cand_name',cand_name):  
                age = input('Enter age : ')
                grade = input('Enter class : ')
                hometown = input('enter hometown : ')
                residence = input('Enter residence : ')
                aim = input('Enter aim : ')
                motto = input('Enter motto : ')
                image = input('Enter image path : ')
                rfid = input('Enter rfid path : ')
                category = input('Enter category name : ')
                data = (cand_name,age,grade,hometown,residence,aim,motto,image,rfid,category)              
                a = db.add_candidate(cand_name,age,grade,hometown,residence,aim,motto,image,rfid,category)
                if a:
                    print(a)
                else:
                    print('done...')
            else:
                print('duplicate detected')

        elif command.lower() == 'edit category':
            old = input('Enter name of category to edit : ')
            new = input('Enter new name of category : ')     
            db.edit_category_name(old,new)
        elif command.lower() == 'categorize nominee':
            category_name = input('Enter the category to view nominees : ')
            h = db.categorize_candidates(category_name)
            for i in h:
                print(i[1])

        else:
            print('command not found...')
        
            

    else:
        print('Good bye buddy...')
        

            

