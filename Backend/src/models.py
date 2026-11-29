import random
import sqlite3

class MakrovModel():
    def __init__(self, db_name : str, order : int) -> None:
        self.db_name  = db_name
        self.order = order
        self.model = dict()
        self.last_name_model = dict()
        self.buildModel()
        if "lastnames" not in db_name.lower():
            self.buildLNModel()
    
    
    def buildModel(self):
        db = sqlite3.connect(f"src/DB/{self.db_name}")
        
        cursor = db.cursor()
        cursor.execute("""
        SELECT name FROM names
        ;
        """)
        
        db.commit()
        nameList = cursor.fetchall()
        
        for name in nameList:
            prefix = "_" * self.order
            name = name[0]
            name = prefix + str(name).lower() + "*"
            for i in range(len(name) - self.order):
                pre = name[i : i+self.order]
                nextChar = name[i+self.order]
                if pre not in self.model.keys():
                    self.model[pre] = list()
                
                self.model[pre].append(nextChar)
                
        db.close()
    
    def buildLNModel(self):
            db = sqlite3.connect(f"src/DB/{self.db_name}")
            
            cursor = db.cursor()
            cursor.execute("""
            SELECT name FROM last_names
            ;
            """)
            
            db.commit()
            nameList = cursor.fetchall()
            
            for name in nameList:
                prefix = "_" * self.order
                name = name[0]
                name = prefix + str(name).lower() + "*"
                for i in range(len(name) - self.order):
                    pre = name[i : i+self.order]
                    nextChar = name[i+self.order]
                    if pre not in self.last_name_model.keys():
                        self.last_name_model[pre] = list()
                    
                    self.last_name_model[pre].append(nextChar)
                    
            db.close()
    
 
    def getNameList(self , model : dict , length:int,allow_existing_names:bool, limit =0):
        db = sqlite3.connect(f"src/DB/{self.db_name}")
                    
        cursor = db.cursor()
        if model == self.model:
            cursor.execute("""
            SELECT name FROM names
            ;
            """)
        elif model == self.last_name_model:
            cursor.execute("""
                        SELECT name FROM last_names
                        ;
                        """)
                    
        db.commit()
        dbNameList = cursor.fetchall()
        compareList = []
        for name in dbNameList:
            name = name[0].lower()
            compareList.append(name)
            
        namelist = []
        if allow_existing_names:
            for i in range(length):
                        name = self.generateName(model, limit)
                        name = name[0].upper() + name[1:]
                        namelist.append(name)

        else:
            i = 0
            while i < length:
                name = self.generateName(model, limit)
                name = name[0].upper() + name[1:]
                if name.lower() in compareList:
                    pass
                else: 
                    namelist.append(name)
                    i += 1
        db.close()
        print(namelist)
        return namelist   
        

    def generateName(self, model : dict , limit :int = 0):
        name = ""
        prefix = "_" * self.order
        nextChar = ""
        
        #initializing
        nextChar = random.choice(model[prefix])
        if nextChar != "*":
            name += nextChar
        
        prefix = prefix[1:] + nextChar
        
        #name loop
        
        if limit > 0:
            while(nextChar != "*" and len(name) < limit):
                    if prefix in model.keys():
                        nextChar = random.choice(model[prefix])
                        if nextChar != "*":
                            name += nextChar
                        prefix = prefix[1:] + nextChar
                
        else:
            while(nextChar != "*"):
                if prefix in model.keys():
                    nextChar = random.choice(model[prefix])
                    if nextChar != "*":
                        name += nextChar
                    prefix = prefix[1:] + nextChar
        return name