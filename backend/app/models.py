from sqlalchemy import (
    Column, Integer, String, Numeric, Text, DateTime, Date,
    ForeignKey, func
)
from sqlalchemy.orm import relationship
from .database import Base


class Vendor(Base):
    """
    Stores vendor registration details.
    This is the 'transactions table' that records login details.
    The `id` serves as the foreign key for inventory_items and transactions.
    """
    __tablename__ = "vendors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    language = Column(String(30), nullable=False, default="Hindi")
    business_type = Column(String(100), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    inventory_items = relationship("InventoryItem", back_populates="vendor", cascade="all, delete-orphan")
    transactions = relationship("Transaction", back_populates="vendor", cascade="all, delete-orphan")


class InventoryItem(Base):
    """
    Stores the items in each vendor's inventory.
    Linked to vendors via vendor_id foreign key.
    """
    __tablename__ = "inventory_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("vendors.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(100), nullable=False)
    stock = Column(Numeric(10, 2), nullable=False, default=0)
    unit = Column(String(20), nullable=False, default="pcs")
    min_stock = Column(Numeric(10, 2), nullable=False, default=0)
    expiry_date = Column(Date, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    vendor = relationship("Vendor", back_populates="inventory_items")


class Transaction(Base):
    """
    Records every sale and expense entry — created from voice input.
    Linked to vendors via vendor_id foreign key.
    """
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("vendors.id", ondelete="CASCADE"), nullable=False, index=True)
    type = Column(String(10), nullable=False)  # 'sale' or 'expense'
    item_name = Column(String(100), nullable=False)
    quantity = Column(Numeric(10, 2), nullable=False, default=0)
    unit_price = Column(Numeric(10, 2), nullable=False, default=0)
    total_amount = Column(Numeric(10, 2), nullable=False, default=0)
    description = Column(Text, nullable=True)
    audio_transcript = Column(Text, nullable=True)
    recorded_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)

    # Relationships
    vendor = relationship("Vendor", back_populates="transactions")
