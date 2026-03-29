"""
Insights router — monthly performance data + TTS summary.
GET /api/v1/insights           → monthly/yearly insights
GET /api/v1/insights/summary   → text summary for TTS
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Vendor
from ..schemas import InsightsResponse, SummaryTextResponse
from ..services.insights_service import get_monthly_insights
from ..services.groq_service import generate_insights_summary
import calendar

router = APIRouter(prefix="/insights", tags=["Insights"])


@router.get("", response_model=InsightsResponse)
def get_insights(
    vendor_id: int = Query(...),
    month: int = Query(...),
    year: int = Query(...),
    db: Session = Depends(get_db),
):
    """
    Get monthly insights:
    - Total sales, expenses, profit
    - Daily average
    - Best day for sales
    - Daily chart data
    - Top 5 selling items
    - Trend forecast
    """
    data = get_monthly_insights(db, vendor_id, month, year)
    return InsightsResponse(**data)


@router.get("/summary", response_model=SummaryTextResponse)
def get_summary_text(
    vendor_id: int = Query(...),
    month: int = Query(...),
    year: int = Query(...),
    db: Session = Depends(get_db),
):
    """
    Generate a natural-language monthly summary for
    text-to-speech playback (in the vendor's preferred language).
    """
    # Get vendor's language preference
    vendor = db.query(Vendor).filter(Vendor.id == vendor_id).first()
    language = vendor.language if vendor else "Hindi"

    # Get insights data
    data = get_monthly_insights(db, vendor_id, month, year)
    month_name = calendar.month_name[month]

    # Generate summary with LLaMA
    summary = generate_insights_summary(
        total_sales=data["totalSales"],
        total_expenses=data["totalExpenses"],
        total_profit=data["totalProfit"],
        top_items=data["topItems"],
        best_day=data.get("bestDay") or {},
        month_name=month_name,
        year=year,
        language=language,
    )

    return SummaryTextResponse(text=summary, language=language)
