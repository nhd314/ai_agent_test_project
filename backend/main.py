from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import uvicorn
from app.routers import agents, chat, auth, knowledge_bases, document_routes
from app.core.config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时执行
    print("Starting Agent API Server...")
    yield
    # 关闭时执行
    print("Shutting down Agent API Server...")

app = FastAPI(
    title="Agent API",
    description="智能体平台后端API",
    version="1.0.0",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 路由注册
app.include_router(agents.router, prefix="/api/agents", tags=["agents"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(knowledge_bases.router, prefix="/api/knowledge-bases", tags=["knowledge_bases"])
app.include_router(document_routes.router, prefix="/api", tags=["documents"])

@app.get("/")
async def root():
    return {"message": "Agent API Server is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )