"""
Insights service — monthly/yearly aggregations, chart data, best day, forecasts.
"""

import calendar
from datetime import date
from sqlalchemy import func, case, cast, Date as DateType, extract
from sqlalchemy.orm import Session
from ..models import Transaction


def get_monthly_insights(db: Session, vendor_id: int, month: int, year: int) -> dict:
    """Aggregate all transaction data for a given month."""

    base_query = db.query(Transaction).filter(
        Transaction.vendor_id == vendor_id,
        extract("month", Transaction.recorded_at) == month,
        extract("year", Transaction.recorded_at) == year,
    )

    # Total sales and expenses
    totals = base_query.with_entities(
        func.coalesce(
            func.sum(case((Transaction.type == "sale", Transaction.total_amount), else_=0)), 0
        ).label("total_sales"),
        func.coalesce(
            func.sum(case((Transaction.type == "expense", Transaction.total_amount), else_=0)), 0
        ).label("total_expenses"),
    ).first()

    total_sales = float(totals.total_sales)
    total_expenses = float(totals.total_expenses)
    total_profit = total_sales - total_expenses

    # Days in month
    days_in_month = calendar.monthrange(year, month)[1]

    # Trading days (days with at least one transaction)
    trading_days = base_query.with_entities(
        func.count(func.distinct(cast(Transaction.recorded_at, DateType)))
    ).scalar() or 1

    daily_average = total_sales / max(trading_days, 1)

    # Best day (by profit)
    daily_data = (
        base_query.with_entities(
            cast(Transaction.recorded_at, DateType).label("tx_date"),
            func.sum(case((Transaction.type == "sale", Transaction.total_amount), else_=0)).label("day_sales"),
            func.sum(case((Transaction.type == "expense", Transaction.total_amount), else_=0)).label("day_expenses"),
        )
        .group_by(cast(Transaction.recorded_at, DateType))
        .all()
    )

    best_day = None
    best_profit = -999999
    for row in daily_data:
        day_profit = float(row.day_sales or 0) - float(row.day_expenses or 0)
        if day_profit > best_profit:
            best_profit = day_profit
            tx_date = row.tx_date
            if hasattr(tx_date, 'strftime'):
                best_day = {
                    "date": tx_date.strftime("%Y-%m-%d"),
                    "profit": day_profit,
                    "label": tx_date.strftime("%A %dth"),
                }
            else:
                best_day = {
                    "date": str(tx_date),
                    "profit": day_profit,
                    "label": str(tx_date),
                }

    # Chart data — daily breakdown
    chart_data = []
    for day in range(1, days_in_month + 1):
        day_date = date(year, month, day)
        if day_date > date.today():
            break

        day_totals = (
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
                cast(Transaction.recorded_at, DateType) == day_date,
            )
            .first()
        )

        s = float(day_totals.sales)
        e = float(day_totals.expenses)
        chart_data.append({
            "day": day,
            "sales": s,
            "expenses": e,
            "profit": s - e,
        })

    # Top items for the month
    top_items = (
        base_query
        .filter(Transaction.type == "sale")
        .with_entities(
            Transaction.item_name.label("name"),
            func.sum(Transaction.total_amount).label("revenue"),
            func.sum(Transaction.quantity).label("quantity"),
        )
        .group_by(Transaction.item_name)
        .order_by(func.sum(Transaction.total_amount).desc())
        .limit(5)
        .all()
    )

    top_items_list = [
        {"name": r.name, "revenue": float(r.revenue), "quantity": float(r.quantity)}
        for r in top_items
    ]

    # Simple forecast based on trend
    if len(chart_data) >= 7:
        last_7 = [d["sales"] for d in chart_data[-7:]]
        prev_7 = [d["sales"] for d in chart_data[-14:-7]] if len(chart_data) >= 14 else last_7
        trend = sum(last_7) / max(len(last_7), 1) - sum(prev_7) / max(len(prev_7), 1)
        forecast = {
            "nextWeekTrend": "up" if trend > 0 else "down",
            "message": f"Sales trending {'up' if trend > 0 else 'down'} by ₹{abs(trend):.0f}/day based on recent data.",
        }
    else:
        forecast = {
            "nextWeekTrend": "up",
            "message": "Not enough data yet for trend analysis. Keep recording entries!",
        }

    return {
        "totalSales": total_sales,
        "totalExpenses": total_expenses,
        "totalProfit": total_profit,
        "dailyAverage": daily_average,
        "bestDay": best_day,
        "topItems": top_items_list,
        "chartData": chart_data,
        "forecast": forecast,
    }


def get_monthly_summaries(db: Session, vendor_id: int, year: int) -> list[dict]:
    """Get sales/expenses/profit for each month of the given year."""
    months_data = []
    month_names = [
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
    ]

    totals_by_month = (
        db.query(
            extract("month", Transaction.recorded_at).label("month"),
            func.sum(case((Transaction.type == "sale", Transaction.total_amount), else_=0)).label("sales"),
            func.sum(case((Transaction.type == "expense", Transaction.total_amount), else_=0)).label("expenses"),
        )
        .filter(
            Transaction.vendor_id == vendor_id,
            extract("year", Transaction.recorded_at) == year,
        )
        .group_by(extract("month", Transaction.recorded_at))
        .all()
    )

    results_by_month = {int(row.month): row for row in totals_by_month}

    for m in range(1, 13):
        row = results_by_month.get(m)
        sales = float(row.sales) if row and row.sales else 0.0
        expenses = float(row.expenses) if row and row.expenses else 0.0
        
        if sales > 0 or expenses > 0:
            months_data.append({
                "month": f"{month_names[m - 1]} {year}",
                "sales": sales,
                "expenses": expenses,
                "profit": sales - expenses,
            })

    return months_data
