from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from app.database import db
from app.models import UserLogin
import secrets

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT settings
SECRET_KEY = "your-super-secret-key-for-sih-project-2024-vedas06"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def authenticate_user(email: str, password: str):
    try:
        user = db.get_user_by_email(email)
        if not user:
            return False
        if not verify_password(password, user.get("password", "")):
            return False
        return user
    except Exception as e:
        print(f"Auth error: {e}")
        return False

def create_user(user_data: dict):
    try:
        # Hash password before storing
        user_data["password"] = get_password_hash(user_data["password"])
        
        # Calculate daily oil goal based on health goal
        health_goal = user_data.get("health_goal", "Maintain")
        if health_goal == "Weight Loss":
            daily_oil_goal = 15.0
        elif health_goal == "Muscle Gain":
            daily_oil_goal = 25.0
        else:
            daily_oil_goal = 20.0
        
        user_data["daily_oil_goal"] = daily_oil_goal
        
        return db.create_user(user_data)
    except Exception as e:
        print(f"Create user error: {e}")
        raise e