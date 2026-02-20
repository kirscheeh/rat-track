from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import database first
from database import engine, Base

# Import models after database
import models

# Import schemas - no rebuild needed anymore
import schemas

# Import all routers
from routers import rats, weights, appointments, treatments, dashboard

# Create all database tables
Base.metadata.create_all(bind=engine)    

# FastAPI app with metadata
app = FastAPI(
    title="Rat Checker API",
    description="A comprehensive API for tracking pet rats' health, weights, and veterinary care",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all routers
app.include_router(rats.router)
app.include_router(weights.router)
app.include_router(appointments.router)
app.include_router(treatments.router)
app.include_router(dashboard.router)

# Root endpoint
@app.get("/")
async def root():
    return {"message": "Welcome to Rat Checker API! 🐭", "docs": "/docs"}

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "rat-checker-api"}

