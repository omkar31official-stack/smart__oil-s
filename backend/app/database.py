import json
import os
from typing import Dict, List, Any

class Database:
    def __init__(self):
        self.users_file = "data/sample_users.json"
        self.recipes_file = "data/sample_recipes.json"
        self._ensure_data_files()
    
    def _ensure_data_files(self):
        """Create data directory and sample files if they don't exist"""
        os.makedirs("data", exist_ok=True)
        
        if not os.path.exists(self.users_file):
            sample_users = {
                "users": [],
                "oil_logs": [],
                "challenges": []
            }
            with open(self.users_file, 'w') as f:
                json.dump(sample_users, f, indent=2)
        
        if not os.path.exists(self.recipes_file):
            sample_recipes = {
                "recipes": [
                    {
                        "id": 1,
                        "name": "Smart Masala Dosa",
                        "cuisine_type": "South Indian",
                        "oil_per_serving": 3.0,
                        "calories": 180,
                        "prep_time": 25,
                        "servings": 2,
                        "ingredients": [
                            "Dosa batter", "Potatoes", "Onions", "Green chilies",
                            "Mustard seeds", "Curry leaves", "Turmeric powder"
                        ],
                        "instructions": [
                            "Heat a non-stick pan with minimal oil",
                            "Spread dosa batter thinly",
                            "Cook until golden brown",
                            "Serve with sambar and chutney"
                        ],
                        "health_tags": ["Low-Oil", "Vegan", "Gluten-Free"],
                        "image_url": "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?ixlib=rb-4.0.3&w=400&h=300&fit=crop",
                        "difficulty": "Easy"
                    },
                    {
                        "id": 2,
                        "name": "Healthy Chana Masala",
                        "cuisine_type": "North Indian",
                        "oil_per_serving": 4.0,
                        "calories": 220,
                        "prep_time": 35,
                        "servings": 3,
                        "ingredients": [
                            "Chickpeas", "Tomatoes", "Onions", "Ginger-garlic paste",
                            "Chana masala spices", "Coriander leaves"
                        ],
                        "instructions": [
                            "Pressure cook chickpeas until soft",
                            "Sauté onions in minimal oil",
                            "Add tomatoes and spices",
                            "Combine with chickpeas and simmer"
                        ],
                        "health_tags": ["Low-Oil", "High-Protein", "Vegetarian"],
                        "image_url": "https://images.unsplash.com/photo-1565557623262-b51c2513a641?ixlib=rb-4.0.3&w=400&h=300&fit=crop",
                        "difficulty": "Medium"
                    },
                    {
                        "id": 3,
                        "name": "Indian Style Salad",
                        "cuisine_type": "Salad",
                        "oil_per_serving": 2.0,
                        "calories": 80,
                        "prep_time": 10,
                        "servings": 1,
                        "ingredients": [
                            "Cucumber", "Tomato", "Onion", "Lemon juice",
                            "Chat masala", "Coriander leaves"
                        ],
                        "instructions": [
                            "Chop all vegetables finely",
                            "Mix with lemon juice and spices",
                            "Garnish with coriander leaves"
                        ],
                        "health_tags": ["Low-Oil", "Low-Calorie", "Quick"],
                        "image_url": "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?ixlib=rb-4.0.3&w=400&h=300&fit=crop",
                        "difficulty": "Easy"
                    }
                ]
            }
            with open(self.recipes_file, 'w') as f:
                json.dump(sample_recipes, f, indent=2)
    
    def _read_json(self, file_path: str) -> Dict:
        with open(file_path, 'r') as f:
            return json.load(f)
    
    def _write_json(self, file_path: str, data: Dict):
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    # User operations
    def get_users(self) -> List[Dict]:
        data = self._read_json(self.users_file)
        return data.get("users", [])
    
    def create_user(self, user_data: Dict) -> Dict:
        data = self._read_json(self.users_file)
        users = data.get("users", [])
        
        # Generate user ID
        user_id = len(users) + 1
        user_data["id"] = user_id
        users.append(user_data)
        
        data["users"] = users
        self._write_json(self.users_file, data)
        return user_data
    
    def get_user_by_email(self, email: str) -> Dict:
        users = self.get_users()
        for user in users:
            if user.get("email") == email:
                return user
        return None
    
    # Recipe operations
    def get_recipes(self) -> List[Dict]:
        data = self._read_json(self.recipes_file)
        return data.get("recipes", [])
    
    def get_recipe_by_id(self, recipe_id: int) -> Dict:
        recipes = self.get_recipes()
        for recipe in recipes:
            if recipe.get("id") == recipe_id:
                return recipe
        return None
    
    # Oil log operations
    def create_oil_log(self, user_id: int, log_data: Dict) -> Dict:
        data = self._read_json(self.users_file)
        oil_logs = data.get("oil_logs", [])
        
        log_id = len(oil_logs) + 1
        log_data["id"] = log_id
        log_data["user_id"] = user_id
        oil_logs.append(log_data)
        
        data["oil_logs"] = oil_logs
        self._write_json(self.users_file, data)
        return log_data
    
    def get_user_oil_logs(self, user_id: int) -> List[Dict]:
        data = self._read_json(self.users_file)
        oil_logs = data.get("oil_logs", [])
        return [log for log in oil_logs if log.get("user_id") == user_id]
    
    # Challenge operations
    def get_challenges(self) -> List[Dict]:
        data = self._read_json(self.users_file)
        return data.get("challenges", [])
    
    def create_challenge(self, challenge_data: Dict) -> Dict:
        data = self._read_json(self.users_file)
        challenges = data.get("challenges", [])
        
        challenge_id = len(challenges) + 1
        challenge_data["id"] = challenge_id
        challenge_data["participants"] = []
        challenges.append(challenge_data)
        
        data["challenges"] = challenges
        self._write_json(self.users_file, data)
        return challenge_data

# Global database instance
db = Database()