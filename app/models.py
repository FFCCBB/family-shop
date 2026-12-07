"""数据模型：四张表 + 状态枚举。

这是整个项目的地基。设计文档第 2 节的领域模型就落在这里。

SQLModel 小抄（第一次读可能陌生）：
  - 一个 class 既是 SQLAlchemy 的"表"，又是 Pydantic 的"数据模型"
  - Field(primary_key=True) 表示主键，Field(default=None) 让数据库自动生成 id
  - Relationship 描述表之间关系，SQLModel 会自动做 join
  - 表里的字段用 "id: int | None = Field(default=None, primary_key=True)" 这种写法，
    是为了让"新建时还没 id"和"从数据库读出来有 id"都能用同一个类
"""

from datetime import datetime, timezone


def utc_now() -> datetime:
    """统一的当前时间工厂。

    新版 SQLModel/SQLAlchemy 要求 datetime 必须带时区信息，
    用 datetime.now() 会报 "Datetime values must have timezone information"。
    存 UTC、显示时再转本地时区，是后端通用做法。
    """
    return datetime.now(timezone.utc)
from decimal import Decimal
from enum import Enum
from typing import Optional

from sqlmodel import Field, Relationship, SQLModel


class WishStatus(str, Enum):
    """需求的状态。

    用 str, Enum 而不是普通 Enum，是为了让它在 JSON 里直接序列化成字符串
    （"wanted"），前端和 SQLite 都能看懂，不用额外转换。

    状态机在设计文档第 2 节：
      WANTED -> CLAIMED -> BOUGHT -> SETTLED
      任意非终态 -> CANCELLED
    """

    WANTED = "wanted"        # 想要，还没人认领
    CLAIMED = "claimed"      # 有人认领了，准备去买
    BOUGHT = "bought"        # 买到了，可以记账
    SETTLED = "settled"      # 钱也结清了，终态
    CANCELLED = "cancelled"  # 取消了，终态


# 状态转换表：键是当前状态，值是允许流转到的状态集合。
# 为什么单独写成一张表？因为"禁止跳跃"这条规则必须一处定义、处处使用，
# 不能靠每个函数里写 if。Phase 1 的 WishService 会用它做校验。
ALLOWED_TRANSITIONS: dict[WishStatus, set[WishStatus]] = {
    WishStatus.WANTED: {WishStatus.CLAIMED, WishStatus.CANCELLED},
    WishStatus.CLAIMED: {WishStatus.BOUGHT, WishStatus.WANTED, WishStatus.CANCELLED},
    WishStatus.BOUGHT: {WishStatus.SETTLED},
    WishStatus.SETTLED: set(),     # 终态，不能再动
    WishStatus.CANCELLED: set(),   # 终态，不能再动
}


class Member(SQLModel, table=True):
    """家庭成员。

    pin_hash 存的是 PIN 的哈希，不是明文——即使是家庭内部也别存明文密码。
    第一版可以先留空，Phase 1 接入简单 PIN 时再填。
    preference 给 Phase 4 的 Agent 用：比如"妈常买无糖豆浆"，
    这样自然语言下单省略规格时可以补全。
    """

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)          # 显示名，比如"妈""我"
    pin_hash: Optional[str] = None
    preference: Optional[str] = None       # 长期画像，Agent 层用
    created_at: datetime = Field(default_factory=utc_now)

    # 反向关系：一个人可以提多个需求、认领多个需求、垫付多笔钱
    proposed_wishes: list["Wish"] = Relationship(
        back_populates="proposer",
        sa_relationship_kwargs={"foreign_keys": "Wish.proposer_id"},
    )
    claimed_wishes: list["Wish"] = Relationship(
        back_populates="claimer",
        sa_relationship_kwargs={"foreign_keys": "Wish.claimer_id"},
    )
    paid_expenses: list["Expense"] = Relationship(back_populates="payer")


class Wish(SQLModel, table=True):
    """需求——整个系统的核心表。

    一条需求 = 谁想要什么 + 现在处于什么状态 + 谁认领了。
    金额不放在这里，而是记在 Expense 表，因为"买到之后才产生钱"。
    """

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True)              # "无糖豆浆"
    spec: Optional[str] = None                  # "两箱，1L装"
    qty: int = Field(default=1, ge=1)           # ge=1 表示数量至少为 1
    status: WishStatus = Field(default=WishStatus.WANTED, index=True)

    # 外键：提出人必填，认领人可空（没人认领时就是 None）
    proposer_id: int = Field(foreign_key="member.id")
    claimer_id: Optional[int] = Field(default=None, foreign_key="member.id")

    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)

    # 关系。两个外键都指向 Member，必须显式告诉 SQLModel 用哪个键，
    # 否则它会报"无法确定连接条件"——这是 SQLModel 多外键的经典坑。
    proposer: Member = Relationship(
        back_populates="proposed_wishes",
        sa_relationship_kwargs={"foreign_keys": "[Wish.proposer_id]"},
    )
    claimer: Optional[Member] = Relationship(
        back_populates="claimed_wishes",
        sa_relationship_kwargs={"foreign_keys": "[Wish.claimer_id]"},
    )
    expenses: list["Expense"] = Relationship(back_populates="wish")


class Expense(SQLModel, table=True):
    """垫付记录：谁为哪条需求垫了多少钱。

    金额用 Decimal 而不是 float——这是设计文档特意强调的。
    float 算 0.1 + 0.2 会得到 0.30000000000000004，
    账本里这种误差不可接受。

    SQLModel/SQLite 对 Decimal 的支持需要一点额外处理（见下方意的注释），
    Phase 3 实现记账时会用一个小技巧：存的时候转 str，读的时候转回 Decimal。
    这里先声明字段类型为 Decimal，把接口定下来。
    """

    id: Optional[int] = Field(default=None, primary_key=True)
    wish_id: int = Field(foreign_key="wish.id")
    payer_id: int = Field(foreign_key="member.id")
    amount: Decimal
    note: Optional[str] = None
    created_at: datetime = Field(default_factory=utc_now)

    wish: Wish = Relationship(back_populates="expenses")
    payer: Member = Relationship(back_populates="paid_expenses")


class Settlement(SQLModel, table=True):
    """结算记录：谁转给谁多少钱，把账抹平。

    比如妈垫了 47 元买了你要的东西，结算就是 from_id=你, to_id=妈, amount=47。
    结算后对应的 Wish 状态改成 SETTLED。
    """

    id: Optional[int] = Field(default=None, primary_key=True)
    from_id: int = Field(foreign_key="member.id")
    to_id: int = Field(foreign_key="member.id")
    amount: Decimal
    note: Optional[str] = None
    created_at: datetime = Field(default_factory=utc_now)
