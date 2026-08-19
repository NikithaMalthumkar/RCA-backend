from fastapi import FastAPI

from app.api.routes import router
from app.database.init_db import init_db

app = FastAPI(
    title="Azure RCA Agent"
)


@app.on_event("startup")
def startup():
    init_db()


app.include_router(router)

