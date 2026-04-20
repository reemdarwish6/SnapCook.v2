"""
Analytics Service
-----------------
Generates dashboard statistics and insights using pandas.
Each function is independently callable and independently testable.
"""

import pandas as pd
from datetime import date, timedelta, datetime
from app.models.inventory import InventoryItem
from app.models.logs import UsageLog


def get_dashboard_summary(user_id: int) -> dict:
    """
    Returns the four top-level KPIs shown on the dashboard:
    total active items, expiring soon, already expired, consumed this week.
    """
    items = InventoryItem.query.filter_by(user_id=user_id, consumed=False).all()
    today = date.today()
    warning = today + timedelta(days=3)

    total = len(items)
    expiring_soon = sum(
        1 for i in items
        if i.expiry_date and today <= i.expiry_date <= warning
    )
    expired = sum(1 for i in items if i.expiry_date and i.expiry_date < today)

    week_ago = datetime.utcnow() - timedelta(days=7)
    consumed_week = InventoryItem.query.filter(
        InventoryItem.user_id == user_id,
        InventoryItem.consumed == True,
        InventoryItem.consumed_at >= week_ago,
    ).count()

    return {
        "total_items": total,
        "expiring_soon": expiring_soon,
        "expired": expired,
        "consumed_this_week": consumed_week,
    }


def get_category_breakdown(user_id: int) -> list:
    """
    Returns item counts grouped by food category.
    Used to render the pie chart on the Insights page.
    """
    items = InventoryItem.query.filter_by(user_id=user_id, consumed=False).all()
    if not items:
        return []
    df = pd.DataFrame([{"category": i.category} for i in items])
    breakdown = df["category"].value_counts().reset_index()
    breakdown.columns = ["category", "count"]
    return breakdown.to_dict(orient="records")


def get_expiry_timeline(user_id: int, days_ahead: int = 14) -> list:
    """
    Returns items sorted by expiry for the next N days.
    Powers the expiry timeline bar chart.
    """
    end_date = date.today() + timedelta(days=days_ahead)
    items = InventoryItem.query.filter(
        InventoryItem.user_id == user_id,
        InventoryItem.consumed == False,
        InventoryItem.expiry_date != None,
        InventoryItem.expiry_date <= end_date,
    ).all()
    if not items:
        return []
    df = pd.DataFrame([{
        "name": i.name,
        "expiry_date": i.expiry_date.isoformat(),
        "days": i.days_until_expiry,
        "urgency": i.urgency_label,
    } for i in items])
    return df.sort_values("days").to_dict(orient="records")


def get_waste_insights(user_id: int) -> dict:
    """
    Analyses waste vs consumption patterns.
    Returns waste rate, most wasted category, and source breakdown.
    """
    items = InventoryItem.query.filter_by(user_id=user_id).all()
    if not items:
        return {"message": "No data yet. Start tracking your inventory!"}

    df = pd.DataFrame([{
        "name": i.name,
        "category": i.category,
        "consumed": i.consumed,
        "expired": (
            i.expiry_date is not None
            and i.expiry_date < date.today()
            and not i.consumed
        ),
        "source": i.source,
    } for i in items])

    total = len(df)
    consumed = int(df["consumed"].sum())
    wasted = int(df["expired"].sum())
    waste_rate = round(wasted / total * 100, 1) if total > 0 else 0.0

    top_waste_category = None
    wasted_df = df[df["expired"]]
    if not wasted_df.empty:
        top_waste_category = wasted_df["category"].value_counts().idxmax()

    return {
        "total_tracked": total,
        "consumed_successfully": consumed,
        "expired_wasted": wasted,
        "waste_rate_pct": waste_rate,
        "top_waste_category": top_waste_category,
        "source_breakdown": df["source"].value_counts().to_dict(),
    }


def get_feature_usage(user_id: int) -> list:
    """
    Returns a breakdown of user actions from the usage log.
    Shows which features are used most.
    """
    logs = UsageLog.query.filter_by(user_id=user_id).all()
    if not logs:
        return []
    df = pd.DataFrame([{"event": l.event_type} for l in logs])
    breakdown = df["event"].value_counts().reset_index()
    breakdown.columns = ["event", "count"]
    return breakdown.to_dict(orient="records")