from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


def create_app() -> FastAPI:
    app = FastAPI(
        title="Master Sheet API",
        description="Master Sheet system for managing client data",
        version="1.0.0"
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173"],  # Vite dev server
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    from app.routers.upload import router as upload_router
    from app.routers.mastersheet import router as mastersheet_router

    app.include_router(upload_router, prefix="/api/v1")
    app.include_router(mastersheet_router, prefix="/api/v1")

    @app.get("/")
    async def root():
        return {"message": "Master Sheet API is running"}

    @app.get("/health")
    async def health_check():
        return {"status": "healthy"}

    return app


app = create_app()