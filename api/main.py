from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.core.config import API_TITLE, API_VERSION, CORS_ORIGINS
from api.routers.recommend import router as recommend_router
from api.services.recommender_service import recommender_service

app = FastAPI(title=API_TITLE, version=API_VERSION)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def load_model() -> None:
    recommender_service.load()


app.include_router(recommend_router)
