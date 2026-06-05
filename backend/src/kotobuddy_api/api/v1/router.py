from fastapi import APIRouter

from kotobuddy_api.api.v1 import (
    auth,
    billing,
    cards,
    folders,
    languages,
    me,
    reader,
    reviews,
    texts,
)

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(me.router, prefix="/me", tags=["me"])
api_router.include_router(billing.router, prefix="/billing", tags=["billing"])
api_router.include_router(reader.router, prefix="/reader", tags=["reader"])
api_router.include_router(texts.router, prefix="/texts", tags=["texts"])
api_router.include_router(folders.router, prefix="/folders", tags=["folders"])
api_router.include_router(cards.router, prefix="/cards", tags=["cards"])
api_router.include_router(reviews.router, prefix="/reviews", tags=["reviews"])
api_router.include_router(languages.router, prefix="/languages", tags=["languages"])
