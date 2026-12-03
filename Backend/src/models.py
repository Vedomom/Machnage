import random
import sqlite3

class MakrovModel():
    def __init__(self, db_name : str, order : int, prior:float = 0.0, withLastNames :bool = False) -> None:
        self.db_name  = db_name
        self.order = order
        self.prior = prior
        self.model = dict()
        self.last_name_model = dict()
        self.buildModel(prior)
        if "lastnames" not in db_name.lower() and withLastNames:
            self.buildLNModel(prior)
    
    
    def buildModel(self, prior : float = 0.0):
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
                    self.model[pre] = dict()
                    
                if nextChar in self.model[pre].keys():
                    self.model[pre][nextChar] += 1
                else:
                    self.model[pre][nextChar] = 1    
        for mkey in self.model.keys():
            for k in self.model[mkey].keys():
                self.model[mkey][k] /= len(self.model[mkey].values())
                
            self.model[mkey]["?"] = prior
                
        db.close()
    
    def buildLNModel(self, prior :float = 0.0):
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
                        self.last_name_model[pre] = dict()


                    if nextChar in self.last_name_model[pre].keys():
                        self.last_name_model[pre][nextChar] += 1
                    else:
                        self.last_name_model[pre][nextChar] = 1
            
            for mkey in self.last_name_model.keys():
                
                for k in self.last_name_model[mkey].keys():
                    self.last_name_model[mkey][k] /= len(self.last_name_model[mkey].values())
                
                #prior addition - add special character that means random letter
                self.last_name_model[mkey]["?"] = prior
            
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
                    print(name)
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

        nextChar = random.choices(list(model[prefix].keys()), model[prefix].values())
        nextChar = str(nextChar[0])
        if nextChar != "*":
            if nextChar == "?":
                #prior - pick random letter
                alph = "q w e r t y u i o p a s d f g h j k l z x c v b n m".split(" ")
                name += random.choice(alph)
                pass 
            else:
                name += nextChar
        
        prefix = prefix[1:] + nextChar
        
        #name loop
        
        if limit > 0:
            while(nextChar != "*" and len(name) < limit):
                    if prefix in model.keys():
                        nextChar = random.choices(list(model[prefix].keys()), model[prefix].values())
                        nextChar = str(nextChar[0])
                        if nextChar != "*":
                            if nextChar == "?":
                                    #prior - pick random letter
                                    alph = "q w e r t y u i o p a s d f g h j k l z x c v b n m".split(" ")
                                    nextChar =random.choice(alph) 
                                    name += nextChar
                                    print("prior: "+name)
                            else:
                                    name += nextChar
                        prefix = prefix[1:] + nextChar
                    else:
                        #katz back-off
                        name += self.back_off(prefix, model, self.order, self.prior, abs(len(name) - limit))
                        if len(name) > limit:
                            name = name[:limit]
                        print("Back-off "+ name)
                        return name
                
        else:
            while(nextChar != "*"):
                if prefix in model.keys():
                    nextChar = random.choices(list(model[prefix].keys()), model[prefix].values())
                    nextChar = str(nextChar[0])
                    if nextChar != "*":
                        if nextChar == "?":
                            #prior - pick random letter
                            alph = "q w e r t y u i o p a s d f g h j k l z x c v b n m".split(" ")
                            nextChar = random.choice(alph) 
                            name += nextChar
                            print("prior: "+name)
                        else:
                            name += nextChar
                    prefix = prefix[1:] + nextChar
                else:
                    #katz back-off
                    name += self.back_off(prefix, model, self.order, self.prior)
                    print("Back-off "+ name)
                    return name
        return name
    
    def back_off(self, prefix:str , model:dict, order:int, prior:float, limit:int = 0):
        print("backing off with order " , order-1)
        print("prefix: " + prefix[1:])
        bo_order = order - 1
        if bo_order <= 0:
            return ''
        #make model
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
        nameList = cursor.fetchall()
        
        bo_model = dict()
        prefix = prefix[1:]
        for name in nameList:
            bo_prefix = "_" * bo_order
            name = name[0]
            name = bo_prefix + str(name).lower() + "*"
            for i in range(len(name) - bo_order):
                pre = name[i : i+bo_order]
                nextChar = name[i+bo_order]
                if pre not in bo_model.keys():
                    bo_model[pre] = dict()
                    
                if nextChar in bo_model[pre].keys():
                    bo_model[pre][nextChar] += 1
                else:
                    bo_model[pre][nextChar] = 1    
        for mkey in bo_model.keys():
            for k in bo_model[mkey].keys():
                bo_model[mkey][k] /= len(bo_model[mkey].values())
                
            bo_model[mkey]["?"] = prior
               
        db.close()      
        bo_name = ''
        #generate name
        if prefix in bo_model.keys():
            
            nextChar = random.choices(list(bo_model[prefix].keys()), bo_model[prefix].values())
            nextChar = str(nextChar[0])
            if nextChar != "*":
                if nextChar == "?":
                    #prior - pick random letter
                    alph = "q w e r t y u i o p a s d f g h j k l z x c v b n m".split(" ")
                    nextChar = random.choice(alph)
                    bo_name += nextChar
                    pass 
                else:
                    bo_name += nextChar
            else:
                return bo_name
        
            prefix = prefix[1:] + nextChar
    
            while(nextChar != "*"):
                    if prefix in bo_model.keys():
                        print(prefix)
                        if limit > 0 and len(bo_name) >= limit:
                            return bo_name
                        nextChar = random.choices(list(bo_model[prefix].keys()), bo_model[prefix].values())
                        nextChar = str(nextChar[0])
                        if nextChar != "*":
                            if nextChar == "?":
                                #prior - pick random letter
                                alph = "q w e r t y u i o p a s d f g h j k l z x c v b n m".split(" ")
                                bo_name += random.choice(alph) 
                                print("prior: "+bo_name)
                            else:
                                bo_name += nextChar
                        prefix = prefix[1:] + nextChar
                    else:
                        #katz back-off
                        print("else : " + prefix)
                        bo_name += str(self.back_off(prefix , model , bo_order, prior, abs(len(bo_name) - limit)))
                        return bo_name
            return bo_name
        else:
            bo_name += str(self.back_off(prefix , model , bo_order, prior,abs(len(bo_name) - limit)))
            return bo_name