import traceback
from app.database import SessionLocal
from app.services.insights_service import get_monthly_summaries
from sqlalchemy import func, case, extract
from app.models import Transaction

try:
    db = SessionLocal()
    vendor_id = 1
    month = 3
    year = 2026

    # 1. Sales Breakdown Test
    print("Testing Sales Breakdown...")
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
    print("Sales OK:", len(sales_rows))

    # 2. Expense Breakdown Test
    print("Testing Expense Breakdown...")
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
    print("Expense OK:", len(expense_rows))

    # 3. Monthly Summaries Test
    print("Testing Monthly Summaries...")
    monthly = get_monthly_summaries(db, vendor_id, year)
    print("Monthly OK:", len(monthly))

except Exception as e:
    traceback.print_exc()

finally:
    try:
        db.close()
    except:
        pass
