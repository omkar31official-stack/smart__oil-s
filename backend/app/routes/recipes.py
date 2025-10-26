from fastapi import APIRouter, HTTPException
from app.database import db
from app.models import RecipeResponse, AIRecommendationRequest
import random

router = APIRouter()

@router.get("/", response_model=list[RecipeResponse])
async def get_all_recipes():
    return db.get_recipes()

@router.get("/{recipe_id}", response_model=RecipeResponse)
async def get_recipe(recipe_id: int):
    recipe = db.get_recipe_by_id(recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return recipe

@router.get("/cuisine/{cuisine_type}", response_model=list[RecipeResponse])
async def get_recipes_by_cuisine(cuisine_type: str):
    recipes = db.get_recipes()
    filtered_recipes = [r for r in recipes if r["cuisine_type"].lower() == cuisine_type.lower()]
    return filtered_recipes

@router.get("/health/{health_tag}", response_model=list[RecipeResponse])
async def get_recipes_by_health_tag(health_tag: str):
    recipes = db.get_recipes()
    filtered_recipes = [r for r in recipes if health_tag.lower() in [tag.lower() for tag in r["health_tags"]]]
    return filtered_recipes

@router.post("/ai-recommendations", response_model=list[RecipeResponse])
async def get_ai_recommendations(request: AIRecommendationRequest):
    all_recipes = db.get_recipes()
    recommended_recipes = []
    
    # Simple AI logic for recommendations
    for recipe in all_recipes:
        score = 0
        
        # Score based on cuisine preference
        if recipe["cuisine_type"] in request.preferred_cuisines:
            score += 3
        
        # Score based on health goal
        if request.health_goal == "Weight Loss" and recipe["oil_per_serving"] <= 5:
            score += 2
        elif request.health_goal == "Muscle Gain" and recipe["calories"] >= 250:
            score += 2
        elif request.health_goal == "Maintain" and 5 <= recipe["oil_per_serving"] <= 10:
            score += 2
        
        # Score based on current oil consumption
        if request.current_oil_consumption > 20 and recipe["oil_per_serving"] <= 5:
            score += 2
        
        if score >= 3:  # Minimum threshold
            recommended_recipes.append(recipe)
    
    # If not enough recommendations, add some random ones
    if len(recommended_recipes) < 3:
        remaining_recipes = [r for r in all_recipes if r not in recommended_recipes]
        recommended_recipes.extend(random.sample(remaining_recipes, min(3 - len(recommended_recipes), len(remaining_recipes))))
    
    return recommended_recipes[:5]  # Return top 5 recommendations

@router.get("/low-oil/{max_oil}", response_model=list[RecipeResponse])
async def get_low_oil_recipes(max_oil: float):
    recipes = db.get_recipes()
    filtered_recipes = [r for r in recipes if r["oil_per_serving"] <= max_oil]
    return filtered_recipes