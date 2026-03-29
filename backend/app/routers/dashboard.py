"""
Dashboard router — today's summary.
GET /api/v1/dashboard/summary → sales, expenses, profit, recent entries, top items
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, case, cast, Date
from datetime import date
from ..database import get_db
from ..models import Transaction
from ..schemas import DashboardSummary, RecentEntry, TopItem

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary(
    vendor_id: int = Query(...),
    db: Session = Depends(get_db),
):
    """
    Aggregate today's data:
    - Total sales / expenses / profit
    - Recent entries (last 10, sorted by time)
    - Top items today (by total revenue)
    """
    today = date.today()

    # Totals
    totals = (
        db.query(
            func.coalesce(
                func.sum(case((Transaction.type == "sale", Transaction.total_amount), else_=0)), 0
            ).label("sales"),
            func.coalesce(
                func.sum(case((Transaction.type == "expense", Transaction.total_amount), else_=0)), 0
            ).label("expenses"),
        )
        .filter(
            Transaction.vendor_id == vendor_id,
            cast(Transaction.recorded_at, Date) == today,
        )
        .first()
    )

    sales = float(totals.sales)
    expenses = float(totals.expenses)

    # Recent entries (last 10)
    recent = (
        db.query(Transaction)
        .filter(
            Transaction.vendor_id == vendor_id,
            cast(Transaction.recorded_at, Date) == today,
        )
        .order_by(Transaction.recorded_at.desc())
        .limit(10)
        .all()
    )

    recent_entries = [
        RecentEntry(
            id=t.id,
            type=t.type,
            description=t.description or f"{t.item_name} × {t.quantity}",
            amount=float(t.total_amount),
            time=t.recorded_at.strftime("%H:%M") if t.recorded_at else "00:00",
        )
        for t in recent
    ]

    # Top items today
    top_items_query = (
        db.query(
            Transaction.item_name.label("name"),
            func.sum(Transaction.quantity).label("quantity"),
            func.sum(Transaction.total_amount).label("revenue"),
        )
        .filter(
            Transaction.vendor_id == vendor_id,
            Transaction.type == "sale",
            cast(Transaction.recorded_at, Date) == today,
        )
        .group_by(Transaction.item_name)
        .order_by(func.sum(Transaction.total_amount).desc())
        .limit(5)
        .all()
    )

    top_items = [
        TopItem(
            name=row.name,
            quantity=float(row.quantity),
            revenue=float(row.revenue),
        )
        for row in top_items_query
    ]

    return DashboardSummary(
        sales=sales,
        expenses=expenses,
        profit=sales - expenses,
        date=today.isoformat(),
        recentEntries=recent_entries,
        topItems=top_items,
    )
