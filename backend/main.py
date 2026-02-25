from fastapi import FastAPI
from fastapi.exceptions import ResponseValidationError
from fastapi.responses import JSONResponse
from database import engine, Base

import models
import schemas
from routers import rats, weights

Base.metadata.create_all(bind=engine)    

app = FastAPI(
    title="Rat Checker API",
    description="A comprehensive API for tracking pet rats' health, weights, and veterinary care",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.include_router(rats.router)
app.include_router(weights.router)

@app.exception_handler(ResponseValidationError)
async def validation_exception_handler(request, exc):
    print(f"ResponseValidationError: {exc}") 
    return JSONResponse(
        status_code=500,
        content={"detail": f"{str(exc)}"}
    )

# Root endpoint
@app.get("/")
async def root():
    return {"message": "Welcome to Rat Checker API! 🐭", "docs": "/docs"}

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "rat-checker-api"}

