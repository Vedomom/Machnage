import sqlite3
from nameData import *

db = sqlite3.connect("src/DB/FirstNames_Fem_UK.db")
cursor = db.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS names (
    id INTEGER PRIMARY KEY NOT NULL,
    name TEXT NOT NULL
)
;
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS last_names (
    id INTEGER PRIMARY KEY NOT NULL,
    name TEXT NOT NULL
)
;
""")

for name in FirstNames_Fem_UK:
    db.execute("""

    INSERT INTO names (name) VALUES (:nameData)
    ;
    """, {"nameData" : name})

for name in LastNames__UK:
    db.execute("""
    
        INSERT INTO last_names (name) VALUES (:nameData)
        ;
        """, {"nameData" : name})

db.commit()
db.close()
