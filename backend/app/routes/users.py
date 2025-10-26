from fastapi import APIRouter, HTTPException, Depends
from app.database import db
from app.models import UserCreate, UserResponse, DashboardResponse, UserLogin
from app.auth import create_user, authenticate_user, create_access_token
from datetime import timedelta
import datetime

router = APIRouter()

@router.post("/signup", response_model=dict)
async def signup(user_data: UserCreate):
    try:
        # Check if user already exists
        existing_user = db.get_user_by_email(user_data.email)
        if existing_user:
            raise HTTPException(status_code=400, detail="Email already registered")
        
        # Create user
        user_dict = user_data.dict()
        created_user = create_user(user_dict)
        
        # Create access token
        access_token_expires = timedelta(minutes=30)
        access_token = create_access_token(
            data={"sub": user_data.email}, expires_delta=access_token_expires
        )
        
        return {
            "message": "User created successfully",
            "user_id": created_user["id"],
            "access_token": access_token,
            "token_type": "bearer"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating user: {str(e)}")

@router.post("/login", response_model=dict)
async def login(user_data: UserLogin):
    try:
        user = authenticate_user(user_data.email, user_data.password)
        if not user:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        access_token_expires = timedelta(minutes=30)
        access_token = create_access_token(
            data={"sub": user_data.email}, expires_delta=access_token_expires
        )
        
        return {
            "message": "Login successful",
            "user_id": user["id"],
            "access_token": access_token,
            "token_type": "bearer"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Login error: {str(e)}")

@router.get("/{user_id}/dashboard", response_model=DashboardResponse)
async def get_dashboard(user_id: int):
    try:
        # Get user data
        users = db.get_users()
        user = next((u for u in users if u["id"] == user_id), None)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Calculate today's oil consumption
        oil_logs = db.get_user_oil_logs(user_id)
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        todays_logs = [log for log in oil_logs if log.get("date") == today]
        todays_oil = sum(log.get("oil_grams", 0) for log in todays_logs)
        
        # Calculate weekly average (simplified)
        weekly_average = todays_oil * 1.2  # Mock calculation
        
        # Get recommended recipes
        all_recipes = db.get_recipes()
        
        # Simple AI recommendation logic
        recommended_recipes = []
        user_cuisines = user.get("preferred_cuisines", [])
        health_goal = user.get("health_goal", "Maintain")
        
        for recipe in all_recipes:
            # Filter by user preferences
            if recipe["cuisine_type"] not in user_cuisines:
                continue
            
            # Filter by health goal
            if health_goal == "Weight Loss" and recipe["oil_per_serving"] > 5:
                continue
            elif health_goal == "Muscle Gain" and recipe["calories"] < 200:
                continue
            
            recommended_recipes.append(recipe)
            
            # Limit to 3 recommendations
            if len(recommended_recipes) >= 3:
                break
        
        # If no recommendations, add some default ones
        if not recommended_recipes:
            recommended_recipes = all_recipes[:3]
        
        # Get active challenges
        challenges = db.get_challenges()
        active_challenges = [ch for ch in challenges if len(ch.get("participants", [])) < 10][:2]
        
        return DashboardResponse(
            user=UserResponse(**user),
            todays_oil=todays_oil,
            daily_oil_goal=user.get("daily_oil_goal", 20.0),
            weekly_average=weekly_average,
            recommended_recipes=recommended_recipes,
            active_challenges=active_challenges
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading dashboard: {str(e)}")

@router.get("/{user_id}/profile", response_model=UserResponse)
async def get_user_profile(user_id: int):
    try:
        users = db.get_users()
        user = next((u for u in users if u["id"] == user_id), None)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return UserResponse(**user)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading profile: {str(e)}")

@router.get("/")
async def get_all_users():
    try:
        users = db.get_users()
        return {"users": users, "count": len(users)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading users: {str(e)}")

@router.delete("/{user_id}")
async def delete_user(user_id: int):
    try:
        users = db.get_users()
        user_index = next((i for i, u in enumerate(users) if u["id"] == user_id), -1)
        
        if user_index == -1:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Also delete user's oil logs
        oil_logs = db.get_user_oil_logs(user_id)
        all_oil_logs = [log for log in db._read_json(db.users_file).get("oil_logs", []) 
                        if log.get("user_id") != user_id]
        
        # Update the data
        data = db._read_json(db.users_file)
        data["users"] = [u for u in data["users"] if u["id"] != user_id]
        data["oil_logs"] = all_oil_logs
        
        db._write_json(db.users_file, data)
        
        return {"message": "User deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting user: {str(e)}")

@router.put("/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user_data: UserCreate):
    try:
        users = db.get_users()
        user_index = next((i for i, u in enumerate(users) if u["id"] == user_id), -1)
        
        if user_index == -1:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Update user data
        updated_user = user_data.dict()
        updated_user["id"] = user_id
        
        # Recalculate daily oil goal
        health_goal = updated_user.get("health_goal", "Maintain")
        if health_goal == "Weight Loss":
            daily_oil_goal = 15.0
        elif health_goal == "Muscle Gain":
            daily_oil_goal = 25.0
        else:
            daily_oil_goal = 20.0
        
        updated_user["daily_oil_goal"] = daily_oil_goal
        
        # Update in database
        data = db._read_json(db.users_file)
        data["users"][user_index] = updated_user
        db._write_json(db.users_file, data)
        
        return UserResponse(**updated_user)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating user: {str(e)}")