"""数据库连接与建表。

设计要点：
  1. 每次请求新建一个 Session，用完关闭——不要在全局变量里共享 Session，
     FastAPI 是并发处理的，共享会串数据。
  2. get_session() 是依赖注入函数，路由里写 `session: Session = Depends(get_session)`
     就能拿到一个干净的数据库会话，请求结束自动关闭。
  3. init_db() 在应用启动时调用一次，建表。SQLite 的 CREATE TABLE IF NOT EXISTS
     是幂等的，重复执行不会破坏已有数据。
"""

from pathlib import Path

from sqlmodel import Session, SQLModel, create_engine

from app.config import settings


def _ensure_db_dir() -> None:
    """确保数据库文件所在目录存在（SQLite 不会自动建父目录）。"""
    Path(settings.db_path).parent.mkdir(parents=True, exist_ok=True)


_ensure_db_dir()

# SQLite 连接串。check_same_thread=False 是 FastAPI 需要的——
# 请求可能在不同线程里用同一个 engine，但每个 Session 仍是独立的。
engine = create_engine(
    f"sqlite:///{settings.db_path}",
    connect_args={"check_same_thread": False},
    echo=False,  # 调试时改成 True 可以看到每条 SQL，练手时建议开一次看看
)


def init_db() -> None:
    """建表。导入所有模型是为了让 SQLModel.metadata 知道要建哪些表。"""
    # noinspection PyUnresolvedReferences
    from app import models  # noqa: F401  导入即注册模型

    SQLModel.metadata.create_all(engine)


def get_session():
    """FastAPI 依赖：提供一个会话，请求结束后自动关闭。"""
    with Session(engine) as session:
        yield session
