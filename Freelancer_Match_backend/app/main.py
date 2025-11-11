from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth_router, profile_router, skill_tag_router
from app.routers.project_router import router as project_router, proposal_router
from app.routers.contract_router import router as contract_router, deliverable_router
from app.routers.message_router import router as message_router
from app.routers.recommendation_router import router as recommendation_router
from app.core.database import Base, engine
from contextlib import asynccontextmanager

# 應用程式啟動時建立資料表
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Shutdown

app = FastAPI(
    title="Freelancer Match API",
    description="Freelancer matching platform API",
    version="1.0.0",
    lifespan=lifespan
)

# 設定 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 根路由
@app.get("/")
async def root():
    return {"status": "success", "message": "Backend is running!"}

# 包含路由
app.include_router(auth_router.router)
app.include_router(profile_router.router)
app.include_router(skill_tag_router.router)
app.include_router(project_router)
app.include_router(proposal_router)
app.include_router(contract_router)
app.include_router(deliverable_router)
app.include_router(message_router)
app.include_router(recommendation_router)
