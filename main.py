from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional
from db import Database

app = FastAPI()
db = Database()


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

@app.post("/submitData")
def submit_data(item: SubmitData):
    try:
        pereval_id = db.add_pereval(item.dict())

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