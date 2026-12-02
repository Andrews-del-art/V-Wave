import sqlite3

class LaunchUtilities():
    def __init__(self):
        self.connect = sqlite3.connect('database/vote_launched.db')
        self.cursor = self.connect.cursor()    

    
    def check_launched_path(self):
        try : 
            query = (f"SELECT path FROM launch WHERE launch_state = ?")
            self.cursor.execute(query,(1,))
            result = self.cursor.fetchone()
            if result:
                print(f'RAW OUTPUT -- {result}')
                print(f"RAW OUTPUT TYPE -- {type(result)}")
                print(f'FORMATTED OUTPUT -- {result[0]}')
                print(f'FPRMATTED OUTPUT TYPE -- {type(result[0])}')
                return result[0] #if isinstance(result,tuple) else result
            else:
                print(result)
                return None
        except sqlite3.Error as e:
            print(e)
    def register_path(self,path,state):
        print(path,state)
        try:            
            self.cursor.execute("DELETE FROM launch")
            query = ("INSERT INTO launch (path,launch_state) VALUES (?,?)")
            self.cursor.execute(query,(path,state))
            self.connect.commit()
            return True
        
        except sqlite3.Error as e:
            print(f'registration error : {e}')

    def toggle_launch_state(self,path,state):
        try : 
            query = ("UPDATE launch SET launch_state = ? WHERE path = ?")
            self.cursor.execute(query,(state,path,))
            self.connect.commit()
            return True
        except sqlite3.Error as e:
            return e
        
        
l = LaunchUtilities()
print(l.check_launched_path())