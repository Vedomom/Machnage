from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from .database import name_databases
from .models import MakrovModel, getNameFromList
import sqlite3

#schemas

class NameResponse(BaseModel):
    names : list


#app
app = FastAPI()
app.frontend("/", directory="../Frontend")


@app.get("/api/db")
def get_db_names():
    return name_databases

@app.get("/api/gen")
def get_generated_names(db_name : str, amount : int, order:int, prior:float , limit:int, with_last_names : bool, allow_existing_names: bool , existing_names_only:bool):
    if existing_names_only:
        return getNameFromList(db_name, amount, with_last_names)
    else:
        nameModel = MakrovModel(db_name, order, prior, with_last_names)
        if not with_last_names or "lastnames" in db_name.lower():
            return nameModel.getNameList(nameModel.model, amount, allow_existing_names, limit)

        namelist = []
        for fn , ln in zip(nameModel.getNameList(nameModel.model, amount, allow_existing_names,limit), nameModel.getNameList(nameModel.last_name_model, amount, allow_existing_names, limit)):
            namelist.append(f"{fn} {ln}")
        return namelist
