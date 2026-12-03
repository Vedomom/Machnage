import sqlite3
from nameData import *


def makeDB(db_name, dataset, lastNamesDB = None):
    db = sqlite3.connect(f"src/DB/{db_name}.db")
    cursor = db.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS names (
        id INTEGER PRIMARY KEY NOT NULL,
        name TEXT NOT NULL
    )
    ;
    """)
    if lastNamesDB:
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS last_names (
            id INTEGER PRIMARY KEY NOT NULL,
            name TEXT NOT NULL
        )
        ;
        """)

    for name in dataset:
        db.execute("""

        INSERT INTO names (name) VALUES (:nameData)
        ;
        """, {"nameData" : name})

    if lastNamesDB:
        for name in lastNamesDB:
            db.execute("""
            
                INSERT INTO last_names (name) VALUES (:nameData)
                ;
                """, {"nameData" : name})

    db.commit()
    db.close()



makeDB("FirstNames_Fem_BRA", FirstNames_Fem_BRA,LastNames_BRA)