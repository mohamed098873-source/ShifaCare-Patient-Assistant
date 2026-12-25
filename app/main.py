from fastapi import FastAPI

from app.api.chat import router as chat_router


app = FastAPI(
    title="ShifaCare Patient Assistant",
    description="API for the ShifaCare Medical Center Assistant",
    version="1.0.0",
)

app.include_router(chat_router)


@app.get("/")
async def root():
    return {"message": "ShifaCare Patient Assistant API is running."}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}