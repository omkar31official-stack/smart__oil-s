from fastapi import APIRouter, HTTPException
from app.database import db
from app.models import OilLogCreate, OilLogResponse
import datetime

router = APIRouter()

@router.post("/", response_model=OilLogResponse)
async def log_oil_consumption(user_id: int, log_data: OilLogCreate):
    # Validate user exists
    users = db.get_users()
    user = next((u for u in users if u["id"] == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Create oil log
    log_dict = log_data.dict()
    created_log = db.create_oil_log(user_id, log_dict)
    
    return OilLogResponse(**created_log)

@router.get("/user/{user_id}", response_model=list[OilLogResponse])
async def get_user_oil_logs(user_id: int):
    # Validate user exists
    users = db.get_users()
    user = next((u for u in users if u["id"] == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    oil_logs = db.get_user_oil_logs(user_id)
    return oil_logs

@router.get("/user/{user_id}/today", response_model=dict)
async def get_todays_oil_consumption(user_id: int):
    oil_logs = db.get_user_oil_logs(user_id)
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    
    todays_logs = [log for log in oil_logs if log.get("date") == today]
    total_oil = sum(log.get("oil_grams", 0) for log in todays_logs)
    
    # Get user's daily goal
    users = db.get_users()
    user = next((u for u in users if u["id"] == user_id), None)
    daily_goal = user.get("daily_oil_goal", 20.0) if user else 20.0
    
    return {
        "total_oil_grams": total_oil,
        "daily_goal_grams": daily_goal,
        "remaining_grams": max(0, daily_goal - total_oil),
        "percentage_used": (total_oil / daily_goal) * 100 if daily_goal > 0 else 0,
        "logs": todays_logs
    }

@router.get("/user/{user_id}/weekly", response_model=dict)
async def get_weekly_oil_consumption(user_id: int):
    oil_logs = db.get_user_oil_logs(user_id)
    
    # Calculate last 7 days (simplified)
    weekly_data = {}
    for i in range(7):
        date = (datetime.datetime.now() - datetime.timedelta(days=i)).strftime("%Y-%m-%d")
        days_logs = [log for log in oil_logs if log.get("date") == date]
        total_oil = sum(log.get("oil_grams", 0) for log in days_logs)
        weekly_data[date] = total_oil
    
    weekly_total = sum(weekly_data.values())
    weekly_average = weekly_total / 7 if weekly_data else 0
    
    return {
        "weekly_total": weekly_total,
        "weekly_average": weekly_average,
        "daily_breakdown": weekly_data
    }