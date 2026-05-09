from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from routers import auth

app = FastAPI(title="ExamPortal")

# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Register routers
app.include_router(auth.router)