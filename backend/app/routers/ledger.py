"""
Ledger router — monthly income statements.
GET /api/v1/ledger → monthly breakdown with sales/expense details
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, case, extract
from ..database import get_db
from ..models import Transaction
from ..schemas import (
    LedgerResponse,
    SalesBreakdownItem,
    ExpenseBreakdownItem,
)
from ..services.insights_service import get_monthly_summaries

router = APIRouter(prefix="/ledger", tags=["Ledger"])


@router.get("", response_model=LedgerResponse)
def get_ledger(
    vendor_id: int = Query(...),
    month: int = Query(...),
    year: int = Query(...),
    db: Session = Depends(get_db),
):
    """
    Get monthly ledger with:
    - Total sales, expenses, net profit
    - Sales breakdown by item (item, qty, unit price, total)
    - Expense breakdown by category
    - Monthly history summaries
    """
    # Sales breakdown
    sales_rows = (
        db.query(
            Transaction.item_name.label("item"),
            func.sum(Transaction.quantity).label("quantity"),
            func.avg(Transaction.unit_price).label("avg_price"),
            func.sum(Transaction.total_amount).label("total"),
        )
        .filter(
            Transaction.vendor_id == vendor_id,
            Transaction.type == "sale",
            extract("month", Transaction.recorded_at) == month,
            extract("year", Transaction.recorded_at) == year,
        )
        .group_by(Transaction.item_name)
        .order_by(func.sum(Transaction.total_amount).desc())
        .all()
    )

    sales_breakdown = [
        SalesBreakdownItem(
            item=row.item,
            quantity=float(row.quantity),
            unitPrice=round(float(row.avg_price), 2),
            total=float(row.total),
        )
        for row in sales_rows
    ]

    total_sales = sum(s.total for s in sales_breakdown)

    # Expense breakdown — group by item_name as "category"
    expense_rows = (
        db.query(
            Transaction.item_name.label("category"),
            func.sum(Transaction.total_amount).label("amount"),
        )
        .filter(
            Transaction.vendor_id == vendor_id,
            Transaction.type == "expense",
            extract("month", Transaction.recorded_at) == month,
            extract("year", Transaction.recorded_at) == year,
        )
        .group_by(Transaction.item_name)
        .order_by(func.sum(Transaction.total_amount).desc())
        .all()
    )

    expense_breakdown = [
        ExpenseBreakdownItem(
            category=row.category,
            amount=float(row.amount),
        )
        for row in expense_rows
    ]

    total_expenses = sum(e.amount for e in expense_breakdown)

    # Monthly summaries for the year
    monthly_summaries = get_monthly_summaries(db, vendor_id, year)

    return LedgerResponse(
        month=month,
        year=year,
        totalSales=total_sales,
        totalExpenses=total_expenses,
        netProfit=total_sales - total_expenses,
        salesBreakdown=sales_breakdown,
        expenseBreakdown=expense_breakdown,
        monthlySummaries=monthly_summaries,
    )
