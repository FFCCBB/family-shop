"""FastAPI 入口。

Phase 0 的目标只有一个：启动后打开 /docs 能看到 Swagger 文档，
证明项目骨架、数据库、路由挂载都通了。

启动命令：
    .venv/Scripts/uvicorn.exe app.main:app --reload
然后浏览器打开 http://127.0.0.1:8000/docs
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import settings
from app.db import init_db
from app.routers import demo

# 显式导入模型：SQLModel 靠"类被定义"来注册到 metadata，
# 如果只等 init_db() 里导入，那么在 lifespan 执行前 metadata 是空的，
# 测试里直接检查表结构会失败。入口处导入一次，保证模型总是已注册。
from app import models  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期：启动时建表，关闭时不用做特别清理。

    为什么不用模块顶层直接 init_db()？
    - lifespan 是 FastAPI 官方推荐方式，能和 reloader、测试客户端正确配合
    - 测试时可以单独控制建表时机
    """
    init_db()
    yield


app = FastAPI(
    title=settings.app_name,
    description="家庭内部需求共享 + 认领 + 记账。设计文档见仓库 family-shop-design.md。",
    version="0.1.0 (Phase 0)",
    lifespan=lifespan,
)


@app.get("/", tags=["健康检查"])
def read_root():
    """根路径，用来快速确认服务活着。"""
    return {"app": settings.app_name, "phase": 0, "docs": "/docs"}


@app.get("/health", tags=["健康检查"])
def health():
    """健康检查接口。将来部署到手机上时，用它确认服务起来没有。"""
    return {"status": "ok"}


# 临时观察接口：Phase 1 正式 CRUD 上线后删除
app.include_router(demo.router)

# Phase 1 会在这里挂载路由：
#   app.include_router(wishes.router, prefix="/wishes", tags=["需求"])
#   app.include_router(expenses.router, prefix="/expenses", tags=["记账"])
