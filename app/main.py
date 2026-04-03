from fastapi import FastAPI
from app.database import Base, engine
from app.routes import projects, sessions

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="TimePilot",
    description="API de suivi du temps par projet",
    version="1.0.0",
)

app.include_router(projects.router)
app.include_router(sessions.router)


@app.get("/", tags=["health"])
def root():
    return {"status": "ok", "app": "TimePilot"}
