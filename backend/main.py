from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.ca_app.routes import router as api_router

app = FastAPI(title="Local GitHub Code Assistant (HF)")

origins = [
    "http://localhost:8501",
    "http://127.0.0.1:8501",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")


@app.get("/health")
def health():
    return {"status": "ok"}
