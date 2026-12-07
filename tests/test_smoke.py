"""Phase 0 冒烟测试：验证骨架能跑起来。

运行：.venv/Scripts/python.exe -m pytest tests/ -v

这三个测试对应设计文档 Phase 0 的验收标准：
  - 应用能导入
  - 四张表能建成
  - 根路径和 /docs 能访问
"""

from fastapi.testclient import TestClient
from sqlmodel import SQLModel

from app.main import app


def test_app_imports():
    """应用能导入，标题正确。"""
    assert app.title == "家里购 API"


def test_four_tables_registered():
    """四张表都注册到 SQLModel 元数据里了。"""
    tables = set(SQLModel.metadata.tables.keys())
    assert {"member", "wish", "expense", "settlement"} <= tables


def test_root_endpoint():
    """根路径返回 200 和阶段信息。"""
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["phase"] == 0


def test_docs_endpoint():
    """Swagger 文档页可访问——Phase 0 的核心验收点。"""
    client = TestClient(app)
    response = client.get("/docs")
    assert response.status_code == 200


def test_health_endpoint():
    """健康检查接口。"""
    client = TestClient(app)
    assert client.get("/health").json() == {"status": "ok"}
