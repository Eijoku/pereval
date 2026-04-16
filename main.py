from fastapi import FastAPI
from fastapi import HTTPException
from pydantic import BaseModel
from typing import List, Optional
from db import Database

app = FastAPI()
db = None


# --------- Pydantic схемы ---------

class User(BaseModel):
    email: str
    fam: str
    name: str
    otc: Optional[str] = None
    phone: str


class Coords(BaseModel):
    latitude: str
    longitude: str
    height: int


class Level(BaseModel):
    winter: Optional[str] = ""
    summer: Optional[str] = ""
    autumn: Optional[str] = ""
    spring: Optional[str] = ""


class Image(BaseModel):
    data: str
    title: str


class SubmitData(BaseModel):
    beauty_title: Optional[str] = ""
    title: str
    other_titles: Optional[str] = ""
    connect: Optional[str] = ""
    add_time: str

    user: User
    coords: Coords
    level: Level
    images: List[Image]


# --------- API ---------

def get_db():
    global db
    if db is None:
        db = Database()
    return db

@app.post("/submitData")
def submit_data(item: SubmitData):
    try:
        pereval_id = get_db().add_pereval(item.model_dump())

        return {
            "status": 200,
            "message": None,
            "id": pereval_id
        }

    except Exception as e:
        return {
            "status": 500,
            "message": str(e),
            "id": None
        }


@app.get("/submitData/{pereval_id}")
def get_submit_data(pereval_id: int):
    pereval = get_db().get_pereval_by_id(pereval_id)
    if not pereval:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    return pereval


@app.patch("/submitData/{pereval_id}")
def update_submit_data(pereval_id: int, item: SubmitData):
    result = get_db().update_pereval(pereval_id, item.model_dump())
    if result["state"] == 0 and result["message"] == "Запись с указанным id не найдена.":
        raise HTTPException(status_code=404, detail=result["message"])
    return result


@app.get("/submitData/")
def get_user_submit_data(user__email: str):
    return get_db().get_perevals_by_email(user__email)
