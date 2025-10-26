// API Configuration
const API_BASE_URL = 'http://localhost:8000/api';
let currentUser = null;
let authToken = null;

// DOM Elements
const loginBtn = document.getElementById('loginBtn');
const signupBtn = document.getElementById('signupBtn');
const logoutBtn = document.getElementById('logoutBtn');
const userMenu = document.getElementById('userMenu');
const userName = document.getElementById('userName');
const loginModal = document.getElementById('loginModal');
const signupModal = document.getElementById('signupModal');
const getStartedBtn = document.getElementById('getStartedBtn');

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupEventListeners();
    loadInitialData();
});

function initializeApp() {
    // Check if user is already logged in (from localStorage)
    const savedUser = localStorage.getItem('smartOilsUser');
    const savedToken = localStorage.getItem('smartOilsToken');
    
    if (savedUser && savedToken) {
        currentUser = JSON.parse(savedUser);
        authToken = savedToken;
        updateUIForLoggedInUser();
    }
}

function setupEventListeners() {
    // Auth buttons
    loginBtn.addEventListener('click', () => showModal(loginModal));
    signupBtn.addEventListener('click', () => showModal(signupModal));
    logoutBtn.addEventListener('click', handleLogout);
    getStartedBtn.addEventListener('click', () => showModal(signupModal));

    // Modal close buttons
    document.querySelectorAll('.close').forEach(closeBtn => {
        closeBtn.addEventListener('click', (e) => {
            e.preventDefault();
            loginModal.style.display = 'none';
            signupModal.style.display = 'none';
        });
    });

    // Form submissions
    document.getElementById('loginForm').addEventListener('submit', handleLogin);
    document.getElementById('signupForm').addEventListener('submit', handleSignup);

    // Modal switching
    document.getElementById('showSignup').addEventListener('click', (e) => {
        e.preventDefault();
        loginModal.style.display = 'none';
        signupModal.style.display = 'block';
    });

    // Click outside modal to close
    window.addEventListener('click', (e) => {
        if (e.target === loginModal) loginModal.style.display = 'none';
        if (e.target === signupModal) signupModal.style.display = 'none';
    });

    // Dashboard interactions
    document.getElementById('logOilBtn').addEventListener('click', showLogOilModal);
    document.getElementById('saveLogBtn').addEventListener('click', handleOilLog);
    
    // Meal time buttons
    document.querySelectorAll('.time-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            document.querySelectorAll('.time-btn').forEach(b => b.classList.remove('active'));
            this.classList.add('active');
        });
    });

    // Suggestion chips
    document.querySelectorAll('.chip').forEach(chip => {
        chip.addEventListener('click', function() {
            const oilAmount = this.getAttribute('data-oil');
            document.getElementById('oilAmount').value = oilAmount;
        });
    });

    // Recipe filters
    document.querySelectorAll('.filter-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            const filter = this.getAttribute('data-filter');
            filterRecipes(filter);
        });
    });
}

// Modal Functions
function showModal(modal) {
    modal.style.display = 'block';
    modal.style.top = '50px'; // Position modal at top
}

function hideModal(modal) {
    modal.style.display = 'none';
}

// Auth Functions
async function handleLogin(e) {
    e.preventDefault();
    
    const email = document.getElementById('loginEmail').value;
    const password = document.getElementById('loginPassword').value;
    
    try {
        const response = await fetch(`${API_BASE_URL}/users/login?email=${encodeURIComponent(email)}&password=${encodeURIComponent(password)}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            authToken = data.access_token;
            currentUser = { id: data.user_id, email: email };
            
            // Save to localStorage
            localStorage.setItem('smartOilsUser', JSON.stringify(currentUser));
            localStorage.setItem('smartOilsToken', authToken);
            
            updateUIForLoggedInUser();
            hideModal(loginModal);
            showNotification('Login successful!', 'success');
            loadDashboardData();
        } else {
            showNotification(data.detail || 'Login failed', 'error');
        }
    } catch (error) {
        console.error('Login error:', error);
        showNotification('Network error. Please try again.', 'error');
    }
}

async function handleSignup(e) {
    e.preventDefault();
    
    // Get selected cuisines
    const selectedCuisines = Array.from(document.querySelectorAll('input[type="checkbox"]:checked'))
                               .map(cb => cb.value);
    
    const formData = {
        email: document.getElementById('signupEmail').value,
        password: document.getElementById('signupPassword').value,
        name: document.getElementById('signupName').value,
        age: parseInt(document.getElementById('signupAge').value),
        weight: parseFloat(document.getElementById('signupWeight').value),
        health_goal: document.getElementById('signupHealthGoal').value,
        preferred_cuisines: selectedCuisines
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/users/signup`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            authToken = data.access_token;
            currentUser = { 
                id: data.user_id, 
                email: formData.email, 
                name: formData.name 
            };
            
            // Save to localStorage
            localStorage.setItem('smartOilsUser', JSON.stringify(currentUser));
            localStorage.setItem('smartOilsToken', authToken);
            
            updateUIForLoggedInUser();
            hideModal(signupModal);
            showNotification('Account created successfully!', 'success');
            loadDashboardData();
        } else {
            showNotification(data.detail || 'Signup failed', 'error');
        }
    } catch (error) {
        console.error('Signup error:', error);
        showNotification('Network error. Please try again.', 'error');
    }
}

function handleLogout() {
    currentUser = null;
    authToken = null;
    localStorage.removeItem('smartOilsUser');
    localStorage.removeItem('smartOilsToken');
    
    updateUIForLoggedOutUser();
    showNotification('Logged out successfully', 'success');
}

function updateUIForLoggedInUser() {
    loginBtn.style.display = 'none';
    signupBtn.style.display = 'none';
    userMenu.style.display = 'flex';
    userName.textContent = currentUser.name || currentUser.email;
}

function updateUIForLoggedOutUser() {
    loginBtn.style.display = 'inline-block';
    signupBtn.style.display = 'inline-block';
    userMenu.style.display = 'none';
    
    // Reset dashboard to default state
    resetDashboard();
}

// Data Loading Functions
async function loadInitialData() {
    // Always load recipes and challenges, even without login
    loadRecipes();
    loadChallenges();
    
    if (currentUser) {
        await loadDashboardData();
    }
}

async function loadDashboardData() {
    if (!currentUser) return;
    
    try {
        const response = await fetch(`${API_BASE_URL}/users/${currentUser.id}/dashboard`);
        
        if (response.ok) {
            const data = await response.json();
            updateDashboard(data);
        } else {
            showNotification('Failed to load dashboard', 'error');
        }
    } catch (error) {
        console.error('Dashboard error:', error);
        showNotification('Error loading dashboard', 'error');
    }
}

function updateDashboard(data) {
    if (!data) return;
    
    // Update oil tracking
    const todaysOil = data.todays_oil || 0;
    const dailyGoal = data.daily_oil_goal || 20;
    const percentage = Math.min((todaysOil / dailyGoal) * 100, 100);
    
    document.getElementById('currentOil').textContent = `${todaysOil}g`;
    document.getElementById('oilGoal').textContent = `of ${dailyGoal}g goal`;
    document.getElementById('oilPercentage').textContent = `${Math.round(percentage)}%`;
    document.getElementById('oilRemaining').textContent = `${Math.max(0, dailyGoal - todaysOil)}g`;
    
    // Update progress circle
    const progressCircle = document.querySelector('.progress-circle circle:last-child');
    const circumference = 314;
    const offset = circumference - (percentage / 100) * circumference;
    if (progressCircle) {
        progressCircle.style.strokeDashoffset = offset;
    }
    
    // Update health insights
    updateHealthInsights(data);
}

function updateHealthInsights(data) {
    const insightsContainer = document.getElementById('healthInsights');
    if (!insightsContainer) return;
    
    const todaysOil = data.todays_oil || 0;
    const dailyGoal = data.daily_oil_goal || 20;
    
    if (todaysOil === 0) {
        insightsContainer.innerHTML = `
            <div class="insight-item positive">
                <i class="fas fa-check-circle"></i>
                <div>
                    <h4>Welcome to SmartOils!</h4>
                    <p>Start tracking your oil consumption to get personalized insights</p>
                </div>
            </div>
        `;
    } else if (todaysOil <= dailyGoal * 0.7) {
        insightsContainer.innerHTML = `
            <div class="insight-item positive">
                <i class="fas fa-check-circle"></i>
                <div>
                    <h4>Great Progress!</h4>
                    <p>You're doing well with your oil consumption. Keep it up!</p>
                </div>
            </div>
        `;
    } else if (todaysOil > dailyGoal) {
        insightsContainer.innerHTML = `
            <div class="insight-item warning">
                <i class="fas fa-exclamation-triangle"></i>
                <div>
                    <h4>Watch Out</h4>
                    <p>You've exceeded your daily oil goal. Try lower-oil options for your next meal.</p>
                </div>
            </div>
        `;
    }
}

async function loadRecipes() {
    try {
        const response = await fetch(`${API_BASE_URL}/recipes/`);
        
        if (response.ok) {
            const recipes = await response.json();
            displayRecipes(recipes);
        } else {
            // If API fails, load sample recipes
            loadSampleRecipes();
        }
    } catch (error) {
        console.error('Recipes load error:', error);
        // Load sample recipes if API is not available
        loadSampleRecipes();
    }
}

function loadSampleRecipes() {
    const sampleRecipes = [
        {
            id: 1,
            name: "Smart Masala Dosa",
            cuisine_type: "South Indian",
            oil_per_serving: 3.0,
            calories: 180,
            prep_time: 25,
            servings: 2,
            ingredients: ["Dosa batter", "Potatoes", "Onions", "Green chilies", "Mustard seeds", "Curry leaves", "Turmeric powder"],
            instructions: ["Heat a non-stick pan with minimal oil", "Spread dosa batter thinly", "Cook until golden brown", "Serve with sambar and chutney"],
            health_tags: ["Low-Oil", "Vegan", "Gluten-Free"],
            image_url: "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?ixlib=rb-4.0.3&w=400&h=300&fit=crop",
            difficulty: "Easy"
        },
        {
            id: 2,
            name: "Healthy Chana Masala",
            cuisine_type: "North Indian",
            oil_per_serving: 4.0,
            calories: 220,
            prep_time: 35,
            servings: 3,
            ingredients: ["Chickpeas", "Tomatoes", "Onions", "Ginger-garlic paste", "Chana masala spices", "Coriander leaves"],
            instructions: ["Pressure cook chickpeas until soft", "Sauté onions in minimal oil", "Add tomatoes and spices", "Combine with chickpeas and simmer"],
            health_tags: ["Low-Oil", "High-Protein", "Vegetarian"],
            image_url: "https://images.unsplash.com/photo-1565557623262-b51c2513a641?ixlib=rb-4.0.3&w=400&h=300&fit=crop",
            difficulty: "Medium"
        },
        {
            id: 3,
            name: "Indian Style Salad",
            cuisine_type: "Salad",
            oil_per_serving: 2.0,
            calories: 80,
            prep_time: 10,
            servings: 1,
            ingredients: ["Cucumber", "Tomato", "Onion", "Lemon juice", "Chat masala", "Coriander leaves"],
            instructions: ["Chop all vegetables finely", "Mix with lemon juice and spices", "Garnish with coriander leaves"],
            health_tags: ["Low-Oil", "Low-Calorie", "Quick"],
            image_url: "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?ixlib=rb-4.0.3&w=400&h=300&fit=crop",
            difficulty: "Easy"
        },
        {
            id: 4,
            name: "Low Oil Biryani",
            cuisine_type: "North Indian",
            oil_per_serving: 6.0,
            calories: 280,
            prep_time: 40,
            servings: 4,
            ingredients: ["Basmati rice", "Mixed vegetables", "Yogurt", "Biryani spices", "Saffron", "Mint leaves"],
            instructions: ["Cook rice separately", "Layer with spiced vegetables", "Steam with minimal oil", "Garnish with fried onions"],
            health_tags: ["Medium-Oil", "High-Fiber", "Vegetarian"],
            image_url: "https://images.unsplash.com/photo-1563379091339-03246963d96c?ixlib=rb-4.0.3&w=400&h=300&fit=crop",
            difficulty: "Medium"
        }
    ];
    
    displayRecipes(sampleRecipes);
}

function displayRecipes(recipes) {
    const recipesGrid = document.getElementById('recipesGrid');
    if (!recipesGrid) return;
    
    recipesGrid.innerHTML = recipes.map(recipe => `
        <div class="recipe-card" data-cuisine="${recipe.cuisine_type.toLowerCase()}" data-oil="${recipe.oil_per_serving}">
            <div class="recipe-image">
                <div class="oil-badge">${recipe.oil_per_serving}g oil</div>
                <img src="${recipe.image_url}" alt="${recipe.name}" onerror="this.src='https://via.placeholder.com/300x200/4CAF50/ffffff?text=Recipe+Image'">
            </div>
            <div class="recipe-content">
                <h3>${recipe.name}</h3>
                <p>${recipe.instructions ? recipe.instructions[0] : 'Delicious healthy recipe'}</p>
                <div class="recipe-meta">
                    <span><i class="fas fa-clock"></i> ${recipe.prep_time} mins</span>
                    <span><i class="fas fa-fire"></i> ${recipe.calories} cal</span>
                    <span><i class="fas fa-utensils"></i> ${recipe.servings} serving</span>
                </div>
                <div class="recipe-tags">
                    ${(recipe.health_tags || []).map(tag => `<span class="tag">${tag}</span>`).join('')}
                </div>
                <button class="btn-recipe" onclick="viewRecipe(${recipe.id})">
                    <i class="fas fa-book-open"></i>
                    View Recipe
                </button>
            </div>
        </div>
    `).join('');
}

async function loadChallenges() {
    try {
        const response = await fetch(`${API_BASE_URL}/challenges/`);
        
        if (response.ok) {
            const challenges = await response.json();
            displayChallenges(challenges);
        } else {
            loadSampleChallenges();
        }
    } catch (error) {
        console.error('Challenges load error:', error);
        loadSampleChallenges();
    }
}

function loadSampleChallenges() {
    const sampleChallenges = [
        {
            id: 1,
            name: "Oil Reduction Warrior",
            description: "Reduce your weekly oil consumption by 20%",
            target: "20% reduction",
            duration_days: 7,
            participants: [1, 2, 3]
        },
        {
            id: 2,
            name: "Healthy Cooking Week", 
            description: "Cook 5 low-oil meals this week",
            target: "5 meals",
            duration_days: 7,
            participants: [1, 2]
        },
        {
            id: 3,
            name: "Family Health Quest",
            description: "Get your family to reduce oil together", 
            target: "4 members",
            duration_days: 14,
            participants: [1]
        }
    ];
    
    displayChallenges(sampleChallenges);
}

function displayChallenges(challenges) {
    const challengesGrid = document.getElementById('challengesGrid');
    if (!challengesGrid) return;
    
    // Show login prompt only if not logged in
    if (!currentUser) {
        challengesGrid.innerHTML = challenges.map(challenge => `
            <div class="challenge-card">
                <div class="challenge-icon">
                    <i class="fas fa-trophy"></i>
                </div>
                <h3>${challenge.name}</h3>
                <p>${challenge.description}</p>
                <div class="challenge-progress">
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: ${(challenge.participants.length / 10) * 100}%"></div>
                    </div>
                    <span>${challenge.participants.length}/10 participants</span>
                </div>
                <button class="btn-challenge" onclick="showModal(signupModal)">
                    Login to Join
                </button>
            </div>
        `).join('');
    } else {
        challengesGrid.innerHTML = challenges.map(challenge => `
            <div class="challenge-card">
                <div class="challenge-icon">
                    <i class="fas fa-trophy"></i>
                </div>
                <h3>${challenge.name}</h3>
                <p>${challenge.description}</p>
                <div class="challenge-progress">
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: ${(challenge.participants.length / 10) * 100}%"></div>
                    </div>
                    <span>${challenge.participants.length}/10 participants</span>
                </div>
                <button class="btn-challenge" onclick="joinChallenge(${challenge.id})">
                    Join Challenge
                </button>
            </div>
        `).join('');
    }
}

// Oil Logging Functions
async function handleOilLog() {
    if (!currentUser) {
        showNotification('Please login to log oil consumption', 'error');
        showModal(signupModal);
        return;
    }
    
    const oilAmount = parseFloat(document.getElementById('oilAmount').value) || 0;
    const activeMeal = document.querySelector('.time-btn.active').getAttribute('data-meal');
    const today = new Date().toISOString().split('T')[0];
    
    const logData = {
        oil_grams: oilAmount,
        meal_type: activeMeal,
        food_description: `Food for ${activeMeal}`,
        date: today
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/oil-logs/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(logData)
        });
        
        if (response.ok) {
            showNotification('Oil consumption logged successfully!', 'success');
            document.getElementById('oilAmount').value = '5';
            loadDashboardData(); // Refresh dashboard
        } else {
            showNotification('Failed to log oil consumption', 'error');
        }
    } catch (error) {
        console.error('Oil log error:', error);
        showNotification('Network error. Please try again.', 'error');
    }
}

// Utility Functions
function showNotification(message, type = 'success') {
    // Remove existing notifications
    const existingNotification = document.querySelector('.notification');
    if (existingNotification) {
        existingNotification.remove();
    }
    
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    // Show notification
    setTimeout(() => notification.classList.add('show'), 100);
    
    // Hide after 3 seconds
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

function filterRecipes(filter) {
    const recipeCards = document.querySelectorAll('.recipe-card');
    
    recipeCards.forEach(card => {
        const cuisine = card.getAttribute('data-cuisine');
        const oil = parseFloat(card.getAttribute('data-oil'));
        
        let show = true;
        
        switch(filter) {
            case 'north indian':
                show = cuisine.includes('north');
                break;
            case 'south indian':
                show = cuisine.includes('south');
                break;
            case 'low-oil':
                show = oil < 5;
                break;
            case 'weight-loss':
                show = oil < 6;
                break;
            default:
                show = true;
        }
        
        card.style.display = show ? 'block' : 'none';
    });
}

function viewRecipe(recipeId) {
    alert(`Recipe details for ID: ${recipeId}\n\nIn a full implementation, this would show the complete recipe with ingredients and instructions.`);
}

async function joinChallenge(challengeId) {
    if (!currentUser) {
        showNotification('Please login to join challenges', 'error');
        showModal(signupModal);
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/challenges/${challengeId}/join`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_id: currentUser.id
            })
        });
        
        if (response.ok) {
            showNotification('Successfully joined the challenge!', 'success');
            loadChallenges(); // Refresh challenges
        } else {
            showNotification('Failed to join challenge', 'error');
        }
    } catch (error) {
        console.error('Join challenge error:', error);
        showNotification('Network error. Please try again.', 'error');
    }
}

function resetDashboard() {
    document.getElementById('currentOil').textContent = '0g';
    document.getElementById('oilGoal').textContent = 'of 20g goal';
    document.getElementById('oilPercentage').textContent = '0%';
    document.getElementById('oilRemaining').textContent = '20g';
    
    const progressCircle = document.querySelector('.progress-circle circle:last-child');
    if (progressCircle) {
        progressCircle.style.strokeDashoffset = '314';
    }
    
    const insightsContainer = document.getElementById('healthInsights');
    if (insightsContainer) {
        insightsContainer.innerHTML = `
            <div class="insight-item positive">
                <i class="fas fa-check-circle"></i>
                <div>
                    <h4>Welcome to SmartOils!</h4>
                    <p>Start tracking your oil consumption to get personalized insights</p>
                </div>
            </div>
        `;
    }
}

function showLogOilModal() {
    if (!currentUser) {
        showNotification('Please login to log oil consumption', 'error');
        showModal(signupModal);
        return;
    }
    // For now, we'll use the existing quick log form in the dashboard
    document.getElementById('dashboard').scrollIntoView({ behavior: 'smooth' });
}

// Smooth scrolling for navigation links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Add animation on scroll
const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -50px 0px'
};

const observer = new IntersectionObserver(function(entries) {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.style.opacity = '1';
            entry.target.style.transform = 'translateY(0)';
        }
    });
}, observerOptions);

// Observe elements for animation
document.querySelectorAll('.dashboard-card, .recipe-card, .challenge-card, .partner-card').forEach(card => {
    card.style.opacity = '0';
    card.style.transform = 'translateY(20px)';
    card.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
    observer.observe(card);
});

console.log('SmartOils Frontend Loaded with Backend Integration!');