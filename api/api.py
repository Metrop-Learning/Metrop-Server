from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
import os, re, pugsql, json

#Connect to ProgreSQL
db_user = os.getenv("DB_USER")
db_password = os.getenv("DB_PASSWORD")
db_host = os.getenv("DB_HOST", "postgres")
db_port = os.getenv("DB_PORT", "5432")
db_name = os.getenv("DB_NAME", "geo_db")
# Create an URL Access for pugsql
db_url = f"postgresql+psycopg2://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
#init pugsql
queries = pugsql.module('sql')
queries.connect(db_url)

def pg_array(items):
    if not items:
        return None
    return '{' + ','.join(
        '"' + str(x).replace('\\', '\\\\').replace('"', '\\"') + '"'
        for x in items
    ) + '}'

#API
api = FastAPI()

#API quiz
class QuizGetRequest(BaseModel):
    type_only:list[str]=[]
    begin:int=0
    size:int=0
    lang:str="en"


@api.post("/quiz/get")
async def serv_all_quiz(body: QuizGetRequest, request: Request, path_name: str = ""):
    rows = queries.getCardsByIndex(
        lang=body.lang,
        typeOnly=pg_array(body.type_only),
        size=body.size,
        begin=body.begin,
    )
    return {
        "count": len(items := list(rows)),
        "items": items,
    }