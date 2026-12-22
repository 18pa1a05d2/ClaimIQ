
from fastapi import FastAPI
from app.api import claims
from app.database.connection import init_db

app = FastAPI(title="ClaimIQ")

# Register claims API
app.include_router(claims.router)

@app.on_event("startup")
def startup():
    init_db()

@app.get("/")
def home():
    return {"message": "Welcome to ClaimIQ"}
