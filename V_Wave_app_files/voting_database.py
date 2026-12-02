import sqlite3
import os
from database.admin_db import manage_database

class ManageVoting():
    def __init__(self,db_instance,path = None,**kwargs):
        print(f'special.....{db_instance}')
        self.adminDB = db_instance
        self.db_path = path
        self.categories = None
        self.table_name = f'voters_info'
        self.prepare_database()

    def prepare_database(self): #self.path is the file path to the admin database
        if hasattr(self,'adminDB'):
            self.categories = self.adminDB.fetch_all_categories()
            self.adminDB.cursor.execute(
                f'''CREATE TABLE IF NOT EXISTS {self.table_name}(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                voter_id TEXT UNIQUE NOT NULL,
                password TEXT UNIQUE NOT NULL,
                rfid TEXT UNIQUE NOT NULL,
                isDoneVoting INTEGER DEFAULT 0,                
                time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
    '''
            )
            self.adminDB.con.commit()
            self.make_cat_tables()
            
    
    def clear_voters(self):
        if hasattr(self,'adminDB'):
            self.adminDB.cursor.execute(f"DELETE FROM {self.table_name}")
            self.adminDB.con.commit()


    def make_eligible_candidates(self,voter_id,password,rfid_number):
        if voter_id and password:
            #try:
            if hasattr(self,'adminDB'):
                query = f"INSERT INTO {self.table_name} (voter_id,password,rfid) VALUES(?,?,?)"
                self.adminDB.cursor.execute(query,(voter_id,password,rfid_number))
                self.adminDB.con.commit()
            #except sqlite3.Error as e:
                #return e
        else:
            return None

    def verify_rfid(self, rfid_number):
        """Verify RFID and return voter information"""
        if hasattr(self, 'adminDB') and rfid_number:
            try:
                # Fixed query - removed the extra '?' and corrected WHERE clause
                self.adminDB.cursor.execute(f"SELECT * FROM {self.table_name}")
                voters = self.adminDB.cursor.fetchall()
                
                if voters:
                    print(voters)
                    for voter in voters:
                        print(voter)
                        if rfid_number in voter[3]:
                            print(voter[1])
                            return voter
                        
                else:
                    print(f"RFID not found: {rfid_number}")
                    return None
                    
            except sqlite3.Error as e:
                print(f"Database error in verify_rfid: {e}")
                return None
        else:
            print("Missing adminDB attribute or empty RFID")
            return None

    def get_voter_by_id(self, voter_id):
        """Get voter information by voter_id"""
        if hasattr(self, 'adminDB') and voter_id:
            try:
                query = f"SELECT * FROM {self.table_name} WHERE voter_id = ?"
                self.adminDB.cursor.execute(query, (voter_id,))
                voter = self.adminDB.cursor.fetchone()
                
                if voter:
                    print(f"Voter found: {voter}")
                    return voter
                else:
                    print(f"Voter ID not found: {voter_id}")
                    return None
                    
            except sqlite3.Error as e:
                print(f"Database error in get_voter_by_id: {e}")
                return None
        else:
            print("Missing adminDB attribute or empty voter_id")
            return None

    def get_all_voters(self):
        """Get all registered voters"""
        if hasattr(self, 'adminDB'):
            try:
                query = f"SELECT * FROM {self.table_name}"
                self.adminDB.cursor.execute(query)
                voters = self.adminDB.cursor.fetchall()
                return voters
            except sqlite3.Error as e:
                print(f"Database error in get_all_voters: {e}")
                return []
        return []

    def make_cat_tables(self):
        if self.categories:
            if isinstance(self.categories,list):
                for category in self.categories:
                    if hasattr(self,'adminDB'):
                        self.adminDB.cursor.execute(
                            f'''CREATE TABLE IF NOT EXISTS {category.replace(' ','_')}(
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            voter_id TEXT UNIQUE NOT NULL,
                            candidate_id TEXT NOT NULL
                            )
                        ''')
                return 'success'
            else:
                return 'Not a List'
            
    def check_existence(self,table,column,value):
        query = f"SELECT {column} FROM {table} WHERE {column} = ?"
        if hasattr(self,'adminDB'):
            self.adminDB.cursor.execute(query,(value,))  # Fixed: added comma for tuple
            output = self.adminDB.cursor.fetchone()
        if output:
            return True
        else:
            return False
        
    def validate_voter(self, voter_id, password):
        """Validate voter credentials - improved version"""
        if hasattr(self, 'adminDB') and voter_id and password:
            try:
                query = f"SELECT * FROM {self.table_name} WHERE voter_id = ? AND password = ?"
                self.adminDB.cursor.execute(query, (voter_id, password))
                voter = self.adminDB.cursor.fetchone()
                
                if voter:
                    print(f"Voter validation successful: {voter[1]}")  # voter[1] is voter_id
                    return True
                else:
                    print(f"Invalid credentials for voter_id: {voter_id}")
                    return False
                    
            except sqlite3.Error as e:
                print(f"Database error in validate_voter: {e}")
                return False
        else:
            print('Missing adminDB attribute or empty credentials')
            return False
    
    def validate_voter_by_rfid(self, rfid_number):
        """Validate voter using RFID and return credentials"""
        voter_info = self.verify_rfid(rfid_number)
        if voter_info:
            return {
                'voter_id': voter_info[1],
                'password': voter_info[2],
                'rfid': voter_info[3],
                'has_voted': voter_info[4]
            }
        return None
            
    def mark_as_voted(self,voter,password):
        if voter and password:
            try:
                if hasattr(self,'adminDB'):
                    query = (f"UPDATE {self.table_name} SET isDoneVoting = ? WHERE voter_id = ?")
                    self.adminDB.cursor.execute(query,(1,voter,))
                    self.adminDB.con.commit()
            except sqlite3.Error as e:
                return e
        else:
            return 'Unsuccessful'
                

    def hasVoted(self,voter):        
        if hasattr(self,'adminDB'):
            query = f'SELECT voter_id FROM {self.table_name} WHERE isDoneVoting = ?'  # Fixed: isDoneVoting not isDonevoting
            self.adminDB.cursor.execute(query,(1,))
            ids = self.adminDB.cursor.fetchall()
            for id in ids:
                if id[0] == voter:
                    print(id[0])
                    return True
            return False  # Moved outside the loop
            
        
    def cast_vote(self,voter,cand,cat):
        try:
            if hasattr(self,'adminDB'):
                try:
                    self.adminDB.cursor.execute(f"INSERT INTO {cat.replace(' ','_')} (voter_id,candidate_id) VALUES (?,?)",(voter,cand))
                    self.adminDB.con.commit()
                    return True
                except sqlite3.IntegrityError:
                    return f'{voter} has already voted'
        except sqlite3.Error as e:
            return e
        
    def delete_cat_tables(self):
        if hasattr(self,'categories'):
            if self.categories:
                for category in self.categories:
                    self.adminDB.cursor.execute(f"DROP TABLE IF EXISTS {category.replace(' ','_')}")
            else:
                print('category not existing')
        else:
            print('attribute error')

    def count_votes_in_category(self,cat):
        if hasattr(self,'categories') and hasattr(self,'adminDB'):
            self.adminDB.cursor.execute(f"SELECT candidate_id, COUNT(*) FROM {cat.replace(' ','_')} GROUP BY candidate_id")
            results = self.adminDB.cursor.fetchall() # [(Nominee1 index,votes_count),(Nominee2_index,votes_count)...]
            return results
        
    def get_label_and_value_in_cat(self,cat):
        if hasattr(self,'adminDB'):
            label_value_set = []
            vote_data = self.count_votes_in_category(cat)
            for info in vote_data:
                name = self.adminDB.show_info('cand_name','id',str(info[0]))
                value = info[1]             
                label_value_set.append((name,value,))
            return label_value_set   
    def return_categories(self):
        if hasattr(self,'categories'):
            return self.categories
        

db = ManageVoting(manage_database('database/V_Wave_presec_elections_database.db'))
if db.hasVoted('Ayisi'):
    print('Yes')
