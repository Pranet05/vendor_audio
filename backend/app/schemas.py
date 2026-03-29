from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, date


# ──── Vendor / Onboarding ───────────────────────────────────────────────────

class InventoryItemCreate(BaseModel):
    name: str
    stock: float
    unit: str = "pcs"

class OnboardRequest(BaseModel):
    name: str
    language: str
    businessType: str
    rawMaterials: List[InventoryItemCreate] = []

class VendorResponse(BaseModel):
    id: int
    name: str
    language: str
    business_type: str
    created_at: datetime

    class Config:
        from_attributes = True


# ──── Transactions ──────────────────────────────────────────────────────────

class TransactionResponse(BaseModel):
    id: int
    vendor_id: int
    type: str
    item_name: str
    quantity: float
    unit_price: float
    total_amount: float
    description: Optional[str] = None
    audio_transcript: Optional[str] = None
    recorded_at: datetime

    class Config:
        from_attributes = True

class VoiceProcessResult(BaseModel):
    transcript: str
    type: str
    item_name: str
    quantity: float
    unit_price: float
    total_amount: float
    description: str
    transaction_id: int


# ──── Dashboard ─────────────────────────────────────────────────────────────

class RecentEntry(BaseModel):
    id: int
    type: str
    description: str
    amount: float
    time: str

class TopItem(BaseModel):
    name: str
    quantity: float
    revenue: float

class DashboardSummary(BaseModel):
    sales: float
    expenses: float
    profit: float
    date: str
    recentEntries: List[RecentEntry]
    topItems: List[TopItem]


# ──── Inventory ─────────────────────────────────────────────────────────────

class InventoryItemResponse(BaseModel):
    id: int
    name: str
    stock: float
    unit: str
    minStock: float
    expiryDays: Optional[int] = None
    status: str

    class Config:
        from_attributes = True

class RestockSuggestion(BaseModel):
    itemId: int
    name: str
    suggestedQty: str
    reason: str

class TomorrowPrepItem(BaseModel):
    item: str
    qty: str
    note: str

class InventoryFullResponse(BaseModel):
    items: List[InventoryItemResponse]
    suggestions: List[RestockSuggestion]
    tomorrowPrep: List[TomorrowPrepItem]


# ──── Insights ──────────────────────────────────────────────────────────────

class ChartDataPoint(BaseModel):
    day: int
    sales: float
    expenses: float
    profit: float

class InsightTopItem(BaseModel):
    name: str
    revenue: float
    quantity: float

class Forecast(BaseModel):
    nextWeekTrend: str
    message: str

class BestDay(BaseModel):
    date: str
    profit: float
    label: str

class InsightsResponse(BaseModel):
    totalSales: float
    totalExpenses: float
    totalProfit: float
    dailyAverage: float
    bestDay: Optional[BestDay] = None
    topItems: List[InsightTopItem]
    chartData: List[ChartDataPoint]
    forecast: Forecast

class SummaryTextResponse(BaseModel):
    text: str
    language: str


# ──── Ledger ────────────────────────────────────────────────────────────────

class SalesBreakdownItem(BaseModel):
    item: str
    quantity: float
    unitPrice: float
    total: float

class ExpenseBreakdownItem(BaseModel):
    category: str
    amount: float

class MonthlySummaryItem(BaseModel):
    month: str
    sales: float
    expenses: float
    profit: float

class LedgerResponse(BaseModel):
    month: int
    year: int
    totalSales: float
    totalExpenses: float
    netProfit: float
    salesBreakdown: List[SalesBreakdownItem]
    expenseBreakdown: List[ExpenseBreakdownItem]
    monthlySummaries: List[MonthlySummaryItem]
