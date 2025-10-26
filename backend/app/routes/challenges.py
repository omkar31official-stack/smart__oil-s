from fastapi import APIRouter, HTTPException
from app.database import db
from app.models import ChallengeCreate, ChallengeResponse

router = APIRouter()

@router.get("/", response_model=list[ChallengeResponse])
async def get_all_challenges():
    return db.get_challenges()

@router.post("/", response_model=ChallengeResponse)
async def create_challenge(challenge_data: ChallengeCreate):
    challenge_dict = challenge_data.dict()
    created_challenge = db.create_challenge(challenge_dict)
    return ChallengeResponse(**created_challenge)

@router.post("/{challenge_id}/join")
async def join_challenge(challenge_id: int, user_id: int):
    challenges = db.get_challenges()
    challenge = next((c for c in challenges if c["id"] == challenge_id), None)
    
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found")
    
    # Validate user exists
    users = db.get_users()
    user = next((u for u in users if u["id"] == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Add user to challenge participants
    if "participants" not in challenge:
        challenge["participants"] = []
    
    if user_id not in challenge["participants"]:
        challenge["participants"].append(user_id)
    
    # Update challenge in database (simplified - in real app, update the file)
    return {"message": "Successfully joined challenge", "challenge_id": challenge_id, "user_id": user_id}

@router.get("/user/{user_id}/active", response_model=list[ChallengeResponse])
async def get_user_active_challenges(user_id: int):
    challenges = db.get_challenges()
    user_challenges = [c for c in challenges if user_id in c.get("participants", [])]
    return user_challenges