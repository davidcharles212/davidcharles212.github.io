from fastapi import FastAPI

from app.database import Base, engine
from app.routes import forum_accounts

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Forum Account Manager")
app.include_router(forum_accounts.router)
