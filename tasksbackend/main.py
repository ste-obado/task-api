#to do list
from database import Base,engine
from routes import tasks,users
from fastapi import FastAPI

Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(tasks)
app.include_router(users)

@app.get("health/live")
def healthcheck():
    return {"status" : "healthy"}
