"""
Transactions router — voice input processing.
POST /api/v1/transactions/voice   → upload audio → Whisper → LLaMA → save
GET  /api/v1/transactions/today   → today's transactions
"""

from fastapi import APIRouter, Depends, UploadFile, File, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, cast, Date
from datetime import date
from ..database import get_db
from ..models import Transaction, InventoryItem
from ..schemas import VoiceProcessResult, TransactionResponse
from ..services.groq_service import transcribe_audio, classify_and_extract

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.post("/voice", response_model=VoiceProcessResult)
def upload_voice_entry(
    audio: UploadFile = File(...),
    vendor_id: int = Query(..., description="Vendor ID"),
    db: Session = Depends(get_db),
):
    """
    Full voice processing pipeline:
    1. Receive audio file
    2. Transcribe with Whisper (handles EN/HI/Hinglish)
    3. Classify & extract with LLaMA 3.1
    4. Save transaction to DB
    5. Auto-update inventory (decrease stock on sale)
    """
    # Read audio bytes
    audio_bytes = audio.file.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Empty audio file")

    # Step 1: Transcribe with Whisper
    transcript = transcribe_audio(audio_bytes, audio.filename or "recording.webm")

    # Step 2: Classify & extract with LLaMA
    extracted = classify_and_extract(transcript)

    # Step 3: Save transaction
    transaction = Transaction(
        vendor_id=vendor_id,
        type=extracted["type"],
        item_name=extracted["item_name"],
        quantity=extracted["quantity"],
        unit_price=extracted["unit_price"],
        total_amount=extracted["total_amount"],
        description=extracted["description"],
        audio_transcript=transcript,
    )
    db.add(transaction)

    # Step 4: Auto-update inventory on sale (decrease stock)
    if extracted["type"] == "sale":
        inv_item = db.query(InventoryItem).filter(
            InventoryItem.vendor_id == vendor_id,
            InventoryItem.name.ilike(f"%{extracted['item_name']}%"),
        ).first()
        if inv_item:
            new_stock = max(0, float(inv_item.stock) - extracted["quantity"])
            inv_item.stock = new_stock

    db.commit()
    db.refresh(transaction)

    return VoiceProcessResult(
        transcript=transcript,
        type=extracted["type"],
        item_name=extracted["item_name"],
        quantity=extracted["quantity"],
        unit_price=extracted["unit_price"],
        total_amount=extracted["total_amount"],
        description=extracted["description"],
        transaction_id=transaction.id,
    )


@router.get("/today", response_model=list[TransactionResponse])
def get_today_transactions(
    vendor_id: int = Query(...),
    db: Session = Depends(get_db),
):
    """Get all transactions for today."""
    today = date.today()
    transactions = (
        db.query(Transaction)
        .filter(
            Transaction.vendor_id == vendor_id,
            cast(Transaction.recorded_at, Date) == today,
        )
        .order_by(Transaction.recorded_at.desc())
        .all()
    )
    return transactions
