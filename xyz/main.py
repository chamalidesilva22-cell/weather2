from datetime import datetime, timezone
from fastapi import FastAPI, Depends, Request
from sqlalchemy.orm import Session
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
import models
import schemas
import services
from database import engine, SessionLocal
from typing import List
from fastapi.middleware.cors import CORSMiddleware

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Weather API Wrapper")

templates = Jinja2Templates(directory="templates")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency: DB Session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# # SEARCH END POINT
@app.get("/search", response_class=HTMLResponse)
async def search_page(request: Request):
    # return templates.TemplateResponse("search.html", {"request": request})
    return templates.TemplateResponse(
        request=request, 
        name="search.html",

    )  
# PUBLIC END POINT
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    # return templates.TemplateResponse("index.html", {"request": request})
    return templates.TemplateResponse(
        request=request, 
        name="index.html",

    ) 

@app.get("/ping")
def ping():
    return {"message": "pong"}

       
@app.get("/history", response_class=HTMLResponse)
def read_all_weather(request: Request,db: Session = Depends(get_db)):
    records = db.query(models.WeatherHistory).all()
     
    return templates.TemplateResponse(
        request=request, 
        name="items.html", 
        context={"records": records},
    )


@app.get("/weatherq", response_class=HTMLResponse)
async def get_weather_ui(request: Request, city: str, db: Session = Depends(get_db)):
    weather = await services.fetch_weather(city)

    if not weather:
        db_weather = models.WeatherHistory(
            city=city,
            temperature=None,
            description="not found"
        )
        db.add(db_weather)
        db.commit()
        db.refresh(db_weather)
    else:
        db_weather = models.WeatherHistory(
            city=city,
            temperature=weather["temperature"],
            description=weather["description"]
        )
        db.add(db_weather)
        db.commit()
        db.refresh(db_weather)

    
    return templates.TemplateResponse(
        request=request, 
        name="weather.html", 
        context={"city": db_weather.city,
        "temperature": db_weather.temperature,
        "description": db_weather.description,
        "timestamp": db_weather.timestamp},
    )