from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from .routers.calculations import router as calc_router
from .routers.reports import router as reports_router
from .auth import router as auth_router
from .routers.profile import router as profile_router

# Make sure tables exist (for dev; in prod you'd usually use Alembic)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="FastAPI Calculator Final Project",
    version="1.0.0",
)

# ----- CORS so frontend (Vite) can talk to backend -----
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,       # allow specific dev origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----- Routers -----
app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(calc_router, prefix="/calculations", tags=["calculations"])
app.include_router(reports_router, prefix="/reports", tags=["reports"])
app.include_router(profile_router, prefix="/profile", tags=["profile"])


@app.get("/")
def read_root():
    return {"message": "FastAPI Calculator API running"}