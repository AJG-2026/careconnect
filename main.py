from fastapi import FastAPI

app = FastAPI(title="CareConnect API")


@app.get("/")
def home():
    return {"message": "Welcome to CareConnect!"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}