import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import uvicorn
from fastapi import FastAPI
from Database.database import create_db_and_tables
import asyncio
from Backend.login.auth import router
from Backend.home_page.api import router1



app = FastAPI(
    title="Travel Assistant",
    version="1.0.0"
)
app.include_router(router)
app.include_router(router1)


@app.get("/Home")
def home():
    return {"Message": "Backend is Running"}


async def startup():
    await create_db_and_tables()

if __name__ == "__main__":
    asyncio.run(startup())
    uvicorn.run("Backend.main:app", host="localhost", port=8000, reload=True)





