"""
Inventory router — stock levels, expiry, restock suggestions, tomorrow's prep.
GET  /api/v1/inventory       → all items with status + suggestions
PATCH /api/v1/inventory/:id  → update item stock
"""

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import InventoryItem
from ..schemas import InventoryFullResponse, InventoryItemResponse
from ..services.inventory_service import (
    compute_stock_status,
    compute_expiry_days,
    get_restock_suggestions,
    get_tomorrow_prep,
)

router = APIRouter(prefix="/inventory", tags=["Inventory"])


@router.get("", response_model=InventoryFullResponse)
def get_inventory(
    vendor_id: int = Query(...),
    db: Session = Depends(get_db),
):
    """
    Get all inventory items with:
    - Status (ok/low/critical) for color-coded stock bars
    - Expiry days for urgency indicators
    - Restock suggestions based on stock levels and sales trends
    - Tomorrow's prep suggestions based on 7-day sales averages
    """
    items = (
        db.query(InventoryItem)
        .filter(InventoryItem.vendor_id == vendor_id)
        .order_by(InventoryItem.name)
        .all()
    )

    items_response = []
    for item in items:
        status = compute_stock_status(item)
        expiry_days = compute_expiry_days(item)

        items_response.append(InventoryItemResponse(
            id=item.id,
            name=item.name,
            stock=float(item.stock),
            unit=item.unit,
            minStock=float(item.min_stock) if item.min_stock else 0,
            expiryDays=expiry_days,
            status=status,
        ))

    suggestions = get_restock_suggestions(db, vendor_id)
    tomorrow_prep = get_tomorrow_prep(db, vendor_id)

    return InventoryFullResponse(
        items=items_response,
        suggestions=suggestions,
        tomorrowPrep=tomorrow_prep,
    )


@router.patch("/{item_id}")
def update_inventory_item(
    item_id: int,
    stock: float = Query(None),
    vendor_id: int = Query(...),
    db: Session = Depends(get_db),
):
    """Update an inventory item's stock."""
    item = db.query(InventoryItem).filter(
        InventoryItem.id == item_id,
        InventoryItem.vendor_id == vendor_id,
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    if stock is not None:
        item.stock = stock

    db.commit()
    db.refresh(item)
    return {"status": "ok", "id": item.id, "stock": float(item.stock)}


@router.post("/{item_id}/restock")
def approve_restock(
    item_id: int,
    vendor_id: int = Query(...),
    db: Session = Depends(get_db),
):
    """Approve a restock suggestion — sets stock to 2x min_stock."""
    item = db.query(InventoryItem).filter(
        InventoryItem.id == item_id,
        InventoryItem.vendor_id == vendor_id,
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    min_stock = float(item.min_stock) if item.min_stock else 10
    item.stock = min_stock * 2
    db.commit()
    db.refresh(item)

    return {"status": "ok", "id": item.id, "newStock": float(item.stock)}
