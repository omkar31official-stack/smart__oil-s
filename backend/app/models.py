from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str
    age: int
    weight: float
    health_goal: str
    preferred_cuisines: List[str]

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    name: str
    age: int
    weight: float
    health_goal: str
    preferred_cuisines: List[str]
    daily_oil_goal: float

class OilLogCreate(BaseModel):
    oil_grams: float
    meal_type: str
    food_description: str
    date: str

class OilLogResponse(BaseModel):
    id: int
    user_id: int
    oil_grams: float
    meal_type: str
    food_description: str
    date: str

class RecipeResponse(BaseModel):
    id: int
    name: str
    cuisine_type: str
    oil_per_serving: float
    calories: int
    prep_time: int
    servings: int
    ingredients: List[str]
    instructions: List[str]
    health_tags: List[str]
    image_url: str
    difficulty: str

class ChallengeCreate(BaseModel):
    name: str
    description: str
    target: str
    duration_days: int

class ChallengeResponse(BaseModel):
    id: int
    name: str
    description: str
    target: str
    duration_days: int
    participants: List[int]

class DashboardResponse(BaseModel):
    user: UserResponse
    todays_oil: float
    daily_oil_goal: float
    weekly_average: float
    recommended_recipes: List[RecipeResponse]
    active_challenges: List[ChallengeResponse]

class AIRecommendationRequest(BaseModel):
    user_id: int
    health_goal: str
    preferred_cuisines: List[str]
    current_oil_consumption: float