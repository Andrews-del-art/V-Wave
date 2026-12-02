import csv
from voting_database import ManageVoting as mv

class CSV_management():
    def __init__(self,csv_path,**kw):
        self.csv_path = csv_path
        self.read_csv_file()
        self.voters_list = None
    
    def read_csv_file(self):
        with open(self.csv_path,'r') as csvFile:
            self.reader = csv.reader(csvFile)
            self.header = next(self.reader)
    
    def check_duplicates(self):
        pass
    
    def validate_csv(self):
        if hasattr(self,'header'):
            if len(self.header) == 3:
                print('csv validated.')
                return True
            else:
                return False
        print('no attribute like that..')
    
    def prepare_voters(self,db_path):
        print(f'path : {db_path}')
        voteDB = mv(db_path,)
        with open(self.csv_path,'r') as file:
            Tcsvfile = csv.reader(file)
            voteDB.clear_voters()
            for row in Tcsvfile:
                voteDB.make_eligible_candidates(row[0],row[1],row[2])
                '''try:
                    voteDB.make_eligible_candidates(row[0],row[1],row[2])
                except Exception as e:
                    voteDB.clear_voters()
                    return f'voter with username : {row[0]} and password {row[1]} and id{row[2]} caused an error...Voters data cleared'''
            return True

