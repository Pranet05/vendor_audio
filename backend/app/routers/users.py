"""
Users router — vendor onboarding.
POST /api/v1/users/onboard  → creates vendor + initial inventory items
GET  /api/v1/users/me        → get vendor profile by vendor_id query param
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Vendor, InventoryItem
from ..schemas import OnboardRequest, VendorResponse

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/onboard", response_model=VendorResponse)
def onboard_vendor(req: OnboardRequest, db: Session = Depends(get_db)):
    """
    Register a new vendor and create their initial inventory items.
    Creates two tables' worth of data:
    1. vendors (profile/login details)
    2. inventory_items (initial stock)
    """
    # Create vendor record
    vendor = Vendor(
        name=req.name,
        language=req.language,
        business_type=req.businessType,
    )
    db.add(vendor)
    db.flush()  # Get the vendor.id before committing

    # Create inventory items linked to vendor via foreign key
    for mat in req.rawMaterials:
        if mat.name.strip():  # Skip empty names
            inv_item = InventoryItem(
                vendor_id=vendor.id,
                name=mat.name.strip(),
                stock=mat.stock,
                unit=mat.unit,
                min_stock=mat.stock * 0.3,  # Default min_stock = 30% of initial
            )
            db.add(inv_item)

    db.commit()
    db.refresh(vendor)
    return vendor


@router.get("/me", response_model=VendorResponse)
def get_profile(vendor_id: int, db: Session = Depends(get_db)):
    """Get vendor profile by ID."""
    vendor = db.query(Vendor).filter(Vendor.id == vendor_id).first()
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    return vendor
