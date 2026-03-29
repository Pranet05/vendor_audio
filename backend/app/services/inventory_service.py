"""
Inventory analysis service — stock status, expiry alerts, restock suggestions, tomorrow's prep.
"""

from datetime import date, timedelta
from sqlalchemy import func, cast, Date
from sqlalchemy.orm import Session
from ..models import InventoryItem, Transaction


def compute_stock_status(item: InventoryItem) -> str:
    """Green / Yellow / Red based on stock vs min_stock."""
    stock = float(item.stock)
    min_stock = float(item.min_stock) if item.min_stock else 0
    if min_stock == 0:
        return "ok"
    if stock <= min_stock * 0.5:
        return "critical"
    if stock < min_stock:
        return "low"
    return "ok"


def compute_expiry_days(item: InventoryItem) -> int | None:
    """Days until expiry, or None if no expiry set."""
    if item.expiry_date is None:
        return None
    delta = item.expiry_date - date.today()
    return max(0, delta.days)


def get_expiry_suggestion(item_name: str, expiry_days: int | None, stock: float) -> str | None:
    """
    Expiry-based suggestions:
    - Really near expiry → sell with caution
    - Near expiry → discount
    """
    if expiry_days is None:
        return None
    if expiry_days <= 1:
        return f"⚠️ {item_name} expires today/tomorrow! Sell with expiry caution notice."
    if expiry_days <= 3:
        return f"💰 {item_name} expires in {expiry_days} days. Consider putting a discount to avoid waste."
    return None


def get_restock_suggestions(db: Session, vendor_id: int) -> list[dict]:
    """
    Generate restock suggestions based on:
    1. Items below min_stock
    2. Items expiring soon with low stock
    3. High-demand items running low (based on recent sales)
    """
    items = db.query(InventoryItem).filter(
        InventoryItem.vendor_id == vendor_id
    ).all()

    suggestions = []
    for item in items:
        stock = float(item.stock)
        min_stock = float(item.min_stock) if item.min_stock else 0
        status = compute_stock_status(item)
        expiry_days = compute_expiry_days(item)

        if status in ("critical", "low"):
            # Calculate suggested qty: at least up to 2x min_stock
            suggested = max(0, min_stock * 2 - stock)
            reason = "Below minimum stock" if status == "low" else "Critically low stock"

            if expiry_days is not None and expiry_days <= 3:
                reason = f"Expiring in {expiry_days} days + low stock"

            suggestions.append({
                "itemId": item.id,
                "name": item.name,
                "suggestedQty": f"{suggested:.0f} {item.unit}",
                "reason": reason,
            })

    return suggestions


def get_tomorrow_prep(db: Session, vendor_id: int) -> list[dict]:
    """
    Based on last 7 days of sales, suggest what to prepare for tomorrow.
    """
    week_ago = date.today() - timedelta(days=7)

    # Get average daily sales per item for the last 7 days
    results = (
        db.query(
            Transaction.item_name,
            func.sum(Transaction.quantity).label("total_qty"),
            func.count(func.distinct(cast(Transaction.recorded_at, Date))).label("days_active"),
        )
        .filter(
            Transaction.vendor_id == vendor_id,
            Transaction.type == "sale",
            cast(Transaction.recorded_at, Date) >= week_ago,
        )
        .group_by(Transaction.item_name)
        .order_by(func.sum(Transaction.total_amount).desc())
        .limit(5)
        .all()
    )

    prep = []
    for row in results:
        avg_daily = float(row.total_qty) / max(row.days_active, 1)
        # Suggest 20% buffer
        suggested = avg_daily * 1.2

        # Check current stock
        inv_item = db.query(InventoryItem).filter(
            InventoryItem.vendor_id == vendor_id,
            InventoryItem.name.ilike(f"%{row.item_name}%"),
        ).first()

        note = "Based on weekly average"
        if inv_item and float(inv_item.stock) < suggested:
            note = "Running low — restock needed"

        prep.append({
            "item": row.item_name,
            "qty": f"{suggested:.0f} units",
            "note": note,
        })

    return prep
