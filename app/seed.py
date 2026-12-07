"""模拟数据填充脚本。

用途：Phase 0-1 阶段没有写操作接口，先塞一套真实感的家庭数据，
这样打开 Swagger 就能看到"清单长什么样"，也方便后面写状态机时对着数据练手。

运行：
    .venv/Scripts/python.exe -m app.seed

设计要点：
  1. 幂等：重复运行不会产生重复数据（检查成员表是否为空）
  2. 覆盖状态机的每种状态：wanted / claimed / bought / settled / cancelled
  3. 用 Decimal 记金额，和 models.py 的字段类型一致
  4. 数据内容故意做成"一看就懂"的家庭场景，而不是 foo/bar 测试串
"""

from decimal import Decimal

from sqlmodel import Session, select

from app.db import engine, init_db
from app.models import Expense, Member, Settlement, Wish, WishStatus


def seed() -> None:
    """往空库里插入一套模拟数据。"""
    init_db()

    with Session(engine) as session:
        # 幂等保护：已经有成员就说明 seed 跑过了，直接返回
        if session.exec(select(Member)).first():
            print("数据库已有数据，跳过 seed。")
            return

        # ---- 1. 家庭成员 ----
        me = Member(name="我", preference="常买无糖豆浆、全麦面包")
        mom = Member(name="妈", preference="降压药、低脂牛奶")
        dad = Member(name="爸", preference="绿茶、旧报纸")
        session.add_all([me, mom, dad])
        session.flush()  # flush 让对象拿到数据库生成的 id，后面才能引用

        # ---- 2. 需求（覆盖五种状态）----
        wishes = [
            Wish(
                title="无糖豆浆", spec="1L 装，两箱", qty=2,
                status=WishStatus.WANTED, proposer_id=mom.id,
            ),
            Wish(
                title="垃圾袋", spec="加厚 60x40，一卷", qty=1,
                status=WishStatus.CLAIMED, proposer_id=me.id, claimer_id=me.id,
            ),
            Wish(
                title="降压药", spec="氨氯地平 5mg，一盒", qty=1,
                status=WishStatus.BOUGHT, proposer_id=mom.id, claimer_id=me.id,
            ),
            Wish(
                title="绿茶", spec="明前龙井 250g", qty=1,
                status=WishStatus.SETTLED, proposer_id=dad.id, claimer_id=me.id,
            ),
            Wish(
                title="过期会员续费", spec="视频会员", qty=1,
                status=WishStatus.CANCELLED, proposer_id=dad.id,
            ),
        ]
        session.add_all(wishes)
        session.flush()

        # ---- 3. 垫付记录 ----
        # 降压药和绿茶都是"我"垫的钱
        bought_wish = next(w for w in wishes if w.title == "降压药")
        settled_wish = next(w for w in wishes if w.title == "绿茶")
        session.add_all([
            Expense(wish_id=bought_wish.id, payer_id=me.id,
                    amount=Decimal("47.50"), note="药店刷的医保卡"),
            Expense(wish_id=settled_wish.id, payer_id=me.id,
                    amount=Decimal("128.00"), note="茶叶店现金"),
        ])

        # ---- 4. 结算记录 ----
        # 绿茶那笔妈已经转给我了；降压药还没结
        session.add(Settlement(
            from_id=mom.id, to_id=me.id, amount=Decimal("128.00"),
            note="绿茶的钱已转",
        ))

        session.commit()
        print("模拟数据已插入：")
        print(f"  成员 {len([me, mom, dad])} 人：我 / 妈 / 爸")
        print(f"  需求 {len(wishes)} 条，覆盖 5 种状态")
        print("  垫付 2 笔 + 结算 1 笔")


if __name__ == "__main__":
    seed()
