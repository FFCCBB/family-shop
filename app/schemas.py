"""API 出入参模型。

为什么有了 models.py 还要 schemas.py？
  - models.py 是"数据库长什么样"，包含 id、外键、内部状态
  - schemas.py 是"接口收发什么"，只暴露该给调用方看的字段
  分离的好处：将来改数据库结构，只要接口契约不变，前端不用改。
  Phase 0 先放两个占位，Phase 1 实现 CRUD 时再补全。
"""

from sqlmodel import SQLModel


class WishCreate(SQLModel):
    """创建一个需求的入参。注意：没有 id、没有 status、没有 claimer_id——
    这些由服务端决定，不能让调用方乱填。"""

    title: str
    spec: str | None = None
    qty: int = 1
    proposer_id: int


class WishRead(SQLModel):
    """需求的出参。"""
    id: int
    title: str
    spec: str | None
    qty: int
    status: str
    proposer_id: int
    claimer_id: int | None
