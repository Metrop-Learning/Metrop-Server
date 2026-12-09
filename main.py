import os
import re
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from jinja2 import Environment, FileSystemLoader, TemplateNotFound
from starlette.routing import Host
import pugsql
import json

from api.api import api

#Connect to ProgreSQL
db_user = os.getenv("DB_USER")
db_password = os.getenv("DB_PASSWORD")
db_host = os.getenv("DB_HOST", "postgres")
db_port = os.getenv("DB_PORT", "5432")
db_name = os.getenv("DB_NAME", "geo_db")
# Create an URL Access for pugsql
db_url = f"postgresql+psycopg2://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"

def pg_array(items):
    if not items:
        return None
    return '{' + ','.join(
        '"' + str(x).replace('\\', '\\\\').replace('"', '\\"') + '"'
        for x in items
    ) + '}'

#init pugsql
queries = pugsql.module('sql')
queries.connect(db_url)

queries.create_quiz_table()

#Import all element from https://github.com/Metrop-Learning/metrop.quiz.database
main_json_path = './data/quiz/dbinfo.json'
with open(main_json_path, 'r', encoding='utf-8') as f:
    file_paths = json.load(f)
base_dir = os.path.dirname(os.path.abspath(main_json_path))
loaded_data = {}
for rel_path in file_paths["QUIZ_LIST"]:
    full_path = os.path.join(base_dir, "content/"+rel_path)
    try:
        with open(full_path, 'r', encoding='utf-8') as sub_file:
            loaded_data[rel_path] = json.load(sub_file)
            card_info = loaded_data[rel_path]["cardInfo"]
            langu = card_info.get("lang", [])
            titleJSON = card_info["Title"]
            textJSON = card_info["Text"]
            if (type(langu) == str):
                langu = [langu.lower()]
            if(type(titleJSON) == str):
                titleJSON = {langu[0].lower():titleJSON}
            if(type(textJSON) == str):
                textJSON = {langu[0].lower():textJSON}
            queries.upsert_card(
                card_key_id=card_info["card_key_id"],
                title=json.dumps(titleJSON),
                text=json.dumps(textJSON),
                langs=pg_array(langu),                                 
                picture_url=card_info.get("pictureURL", "None"),
                set_info=card_info.get("setInfo", "WD"),
                groups=pg_array(card_info.get("group", [])),           
                types=pg_array(loaded_data[rel_path].get("type", [])),
                list=json.dumps(loaded_data[rel_path].get("list")),
            )
        print(f"Successfully loaded: {rel_path}")
    except FileNotFoundError:
        print(f"Warning: File not found at {full_path}")
    except json.JSONDecodeError:
        print(f"Error: {rel_path} is not a valid JSON file.")

# LANDING PAGE only
landing = FastAPI()

ROOT_LANDING = "./views/landing"

landing_templates = Jinja2Templates(directory=ROOT_LANDING)

@landing.get("/{path_name:path}")
async def serve_public(request: Request, path_name: str = ""):
    if not path_name:
        return landing_templates.TemplateResponse(request, "index.html", {})
    
    #Avoid useless fetch
    if path_name.lower().endswith((".sass", ".scss",".sh",".gitignore")):
        raise HTTPException(status_code=403)

    file_path = os.path.join(ROOT_LANDING, path_name)

    # if End like /folder/ or /folder 
    if os.path.isdir(file_path):
        index_path = os.path.join(file_path, "index.html")
        # Verify if exist
        if os.path.isfile(index_path):
            rel_path = os.path.relpath(index_path, ROOT_LANDING).replace("\\", "/")
            return landing_templates.TemplateResponse(request, rel_path, {})
        # Will be change to a real 404 page
        return main_templates.TemplateResponse(request,"404.html", status_code=404)

    # If it's a static file
    if os.path.isfile(file_path):
        if path_name.lower().endswith(".html"):
            return landing_templates.TemplateResponse(request, path_name, {})
        # The static file are return here
        return FileResponse(file_path)

    # Unknow Error
    return main_templates.TemplateResponse(request,"404.html", status_code=404)



# MAIN (geo game) PAGE only
main = FastAPI()

ROOT_MAIN = "./views/main"

main_templates = Jinja2Templates(directory=ROOT_MAIN)

@main.get("/{path_name:path}")
async def serve_public(request: Request, path_name: str = ""):
    if not path_name:
        return main_templates.TemplateResponse(request, "index.html", {})
    
    #Avoid useless fetch
    if path_name.lower().endswith((".sass", ".scss",".sh",".gitignore")):
        raise HTTPException(status_code=403)

    file_path = os.path.join(ROOT_MAIN, path_name)

    # if End like /folder/ or /folder 
    if os.path.isdir(file_path):
        index_path = os.path.join(file_path, "index.html")
        # Verify if exist
        if os.path.isfile(index_path):
            rel_path = os.path.relpath(index_path, ROOT_MAIN).replace("\\", "/")
            return main_templates.TemplateResponse(request, rel_path, {})
        # Will be change to a real 404 page
        return main_templates.TemplateResponse(request,"404.html", status_code=404)

    # If it's a static file
    if os.path.isfile(file_path):
        if path_name.lower().endswith(".html"):
            return main_templates.TemplateResponse(request, path_name, {})
        # The static file are return here
        return FileResponse(file_path)

    # Unknow Error
    return main_templates.TemplateResponse(request,"404.html", status_code=404)




app = FastAPI()

app.router.routes = [
    Host("metrop-geo.fr",app=landing),
    Host("app.metrop-geo.fr",app=main),
    Host("api.metrop-geo.fr",app=api),
    Host("localhost",app=landing),
    Host("app.localhost",app=main),
    Host("api.localhost",app=api),
]