from fastapi import FastAPI
from sqlalchemy import text
from database import engine

app = FastAPI(title="CareConnect API")


@app.get("/")
def home():
    return {"message": "Welcome to CareConnect!"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/db-health")
def database_health():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return {"database": "connected"}