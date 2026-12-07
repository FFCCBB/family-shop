"""临时只读接口：把模拟数据显示在 Swagger 里，方便直观看到数据。

注意：这些接口会在 Phase 1 被正式的 CRUD 路由取代。
保留它们是练手期的"观察窗口"——写完 seed 后打开 /docs 点一下就能确认数据进去了。
Phase 1 正式路由上线后会删掉这个文件。
"""

from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.db import get_session
from app.models import Expense, Member, Settlement, Wish

router = APIRouter(prefix="/demo", tags=["临时-数据观察"])


@router.get("/members", summary="查看所有家庭成员")
def list_members(session: Session = Depends(get_session)):
    return session.exec(select(Member)).all()


@router.get("/wishes", summary="查看所有需求")
def list_wishes(session: Session = Depends(get_session)):
    return session.exec(select(Wish)).all()


@router.get("/expenses", summary="查看所有垫付记录")
def list_expenses(session: Session = Depends(get_session)):
    return session.exec(select(Expense)).all()


@router.get("/settlements", summary="查看所有结算记录")
def list_settlements(session: Session = Depends(get_session)):
    return session.exec(select(Settlement)).all()


@router.get("/overview", summary="一眼看全：各表数据条数")
def overview(session: Session = Depends(get_session)):
    """汇总接口，先确认 seed 数据都在。"""
    return {
        "members": len(session.exec(select(Member)).all()),
        "wishes": len(session.exec(select(Wish)).all()),
        "expenses": len(session.exec(select(Expense)).all()),
        "settlements": len(session.exec(select(Settlement)).all()),
    }
