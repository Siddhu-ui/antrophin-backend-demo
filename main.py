from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, validator
from datetime import datetime

app = FastAPI(title="Antriofin Risk Engine API", version="1.0.0")


# -----------------------------
# Request Model (Validation)
# -----------------------------
class ExpenseInput(BaseModel):
    amount: float = Field(..., gt=0, description="Expense amount must be > 0")
    category: str = Field(..., min_length=1)
    monthly_budget: float = Field(..., gt=0)
    spent_so_far: float = Field(..., ge=0)
    day_of_month: int | None = Field(
        default=None, ge=1, le=31, description="Optional: current day of month"
    )

    @validator("category")
    def normalize_category(cls, v):
        return v.strip().lower()


# -----------------------------
# Config / Intelligence Layers
# -----------------------------
CATEGORY_WEIGHTS = {
    "food": 0.9,
    "bills": 0.8,
    "health": 0.85,
    "transport": 0.95,
    "education": 0.9,
    "entertainment": 1.1,
    "shopping": 1.2,
    "luxury": 1.4,
}

# If user is overspending early in month → increase risk
EARLY_MONTH_THRESHOLD = 10   # days
EARLY_MONTH_BOOST = 1.1      # +10% risk


# -----------------------------
# Core Risk Engine
# -----------------------------
def calculate_risk(data: ExpenseInput):
    total_spent = data.spent_so_far + data.amount

    if total_spent < 0:
        raise HTTPException(status_code=400, detail="Invalid spending values")

    # Base utilization
    utilization = total_spent / data.monthly_budget

    # Category-based adjustment
    weight = CATEGORY_WEIGHTS.get(data.category, 1.0)
    adjusted_utilization = utilization * weight

    # Time-based adjustment (optional)
    day = data.day_of_month or datetime.now().day
    if day <= EARLY_MONTH_THRESHOLD and adjusted_utilization > 0.5:
        adjusted_utilization *= EARLY_MONTH_BOOST

    # Risk score (0–100 cap)
    risk_score = min(int(adjusted_utilization * 100), 100)

    # Budget status
    budget_remaining = data.monthly_budget - total_spent
    is_over_budget = total_spent > data.monthly_budget

    # -----------------------------
    # Risk Classification + Nudges
    # -----------------------------
    if adjusted_utilization < 0.5:
        risk_level = "Low"
        message = "✅ You’re comfortably within budget. This expense looks safe."

    elif adjusted_utilization < 0.8:
        risk_level = "Medium"
        message = (
            "⚠️ You’re getting close to your budget. "
            "Consider limiting non-essential spending."
        )

    else:
        risk_level = "High"
        if is_over_budget:
            message = (
                "🚨 This purchase exceeds your monthly budget. "
                "Consider postponing or reducing the amount."
            )
        else:
            message = (
                "⚠️ High risk — you’re very close to your budget limit. "
                "Proceed carefully."
            )

    # -----------------------------
    # Response
    # -----------------------------
    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "message": message,
        "insights": {
            "total_spent_after_purchase": total_spent,
            "budget_remaining": max(budget_remaining, 0),
            "category_used": data.category,
            "category_weight": weight,
            "day_of_month": day,
        },
    }


# -----------------------------
# API Routes
# -----------------------------
@app.get("/")
def root():
    return {"message": "🚀 Antriofin Risk Engine is running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/risk")
def get_risk(data: ExpenseInput):
    return calculate_risk(data)