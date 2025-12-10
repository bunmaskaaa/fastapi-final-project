from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import engine
from .models import Base

from .auth import router as auth_router
from .routers.calculations import router as calc_router
from .routers.profile import router as profile_router
from .routers.reports import router as reports_router


# ✅ Create DB tables
Base.metadata.create_all(bind=engine)


app = FastAPI(title="FastAPI Final Project")


# ✅ CORS (for frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ✅ Register routers
app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(calc_router, prefix="/calculations", tags=["calculations"])
app.include_router(profile_router, prefix="/profile", tags=["profile"])
app.include_router(reports_router, prefix="/reports", tags=["reports"])


@app.get("/")
def root():
    return {"status": "Backend is running"}