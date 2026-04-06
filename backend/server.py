from fastapi import FastAPI, APIRouter, HTTPException, Depends, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timedelta
from passlib.context import CryptContext
import jwt
from enum import Enum
import random
import string
from collections import defaultdict
import time
import httpx
import asyncio

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Security
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()
SECRET_KEY = os.environ.get("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30 * 24 * 60  # 30 days

# Rate Limiting
rate_limit_store = defaultdict(list)
RATE_LIMIT_PER_MINUTE = int(os.environ.get("RATE_LIMIT_PER_MINUTE", 60))

def rate_limit_check(request: Request):
    """Simple rate limiting middleware"""
    client_ip = request.client.host
    current_time = time.time()
    
    # Clean old requests (older than 1 minute)
    rate_limit_store[client_ip] = [
        req_time for req_time in rate_limit_store[client_ip]
        if current_time - req_time < 60
    ]
    
    # Check if rate limit exceeded
    if len(rate_limit_store[client_ip]) >= RATE_LIMIT_PER_MINUTE:
        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please try again later."
        )
    
    # Add current request
    rate_limit_store[client_ip].append(current_time)

# Create the main app
app = FastAPI(
    title="GigPro API",
    version="1.0.0",
    description="Gig jobs platform with rewards and referrals",
    docs_url="/api/docs" if os.environ.get("ENVIRONMENT") != "production" else None,
    redoc_url="/api/redoc" if os.environ.get("ENVIRONMENT") != "production" else None
)
api_router = APIRouter(prefix="/api", dependencies=[Depends(rate_limit_check)])

# ============= ENUMS =============
class UserTier(str, Enum):
    FREE = "free"
    PRO = "pro"

class JobSource(str, Enum):
    LINKEDIN = "linkedin"
    UPWORK = "upwork"
    FIVERR = "fiverr"
    INDEED = "indeed"
    TOTALJOBS = "totaljobs"
    CVLIBRARY = "cv-library"

# ============= MODELS =============

# User Models
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    full_name: str
    tier: UserTier = UserTier.FREE
    referral_code: str = Field(default_factory=lambda: ''.join(random.choices(string.ascii_uppercase + string.digits, k=8)))
    referred_by: Optional[str] = None
    skills: List[str] = []
    location: Optional[str] = None
    bio: Optional[str] = None
    avatar: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class UserProfile(BaseModel):
    full_name: Optional[str] = None
    skills: Optional[List[str]] = None
    location: Optional[str] = None
    bio: Optional[str] = None
    avatar: Optional[str] = None

# Job Models
class Job(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    company: str
    source: JobSource
    description: str
    pay_rate: str
    skills: List[str]
    location: str
    job_type: str  # full-time, part-time, contract, freelance
    remote: bool = False
    posted_date: datetime = Field(default_factory=datetime.utcnow)
    ai_score: Optional[float] = None
    visible_to_free: bool = True

class JobApplication(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    job_id: str
    status: str = "applied"
    applied_at: datetime = Field(default_factory=datetime.utcnow)
    notes: Optional[str] = None

# Wallet Models (Simplified - Rewards Only)
class Wallet(BaseModel):
    user_id: str
    fiat_balance: float = 0.0
    reward_points: int = 0
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class WalletTransaction(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    type: str  # deposit, withdrawal, reward
    amount: float
    description: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

# Rewards Models
class RewardActivity(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    activity_type: str  # job_apply, referral
    points_earned: int
    description: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class Referral(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    referrer_id: str
    referee_id: str
    bonus_earned: float = 0.0
    status: str = "pending"
    created_at: datetime = Field(default_factory=datetime.utcnow)

# ============= UTILITIES =============

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
        user = await db.users.find_one({"id": user_id})
        if user is None:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# ============= ADZUNA API CLIENT =============

class AdzunaClient:
    """Client for Adzuna Jobs API"""
    
    BASE_URL = "https://api.adzuna.com/v1/api/jobs"
    
    def __init__(self, app_id: str, app_key: str):
        self.app_id = app_id
        self.app_key = app_key
        self.client = httpx.AsyncClient(timeout=10.0)
    
    async def search_jobs(
        self,
        country: str = "us",
        search_query: str = "",
        location: str = None,
        page: int = 1,
        results_per_page: int = 20
    ) -> Dict:
        """Search for jobs using Adzuna API"""
        try:
            params = {
                'app_id': self.app_id,
                'app_key': self.app_key,
                'results_per_page': min(results_per_page, 50),
                'what': search_query
            }
            
            if location:
                params['where'] = location
            
            url = f"{self.BASE_URL}/{country}/search/{page}"
            
            logger.info(f"Fetching jobs from Adzuna: {search_query} in {location or 'any location'}")
            
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            
            return response.json()
        except httpx.HTTPError as e:
            logger.error(f"Adzuna API error: {str(e)}")
            # Fall back to empty results on error
            return {"results": [], "count": 0}
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()

# Initialize Adzuna client
adzuna_app_id = os.environ.get("ADZUNA_APP_ID", "")
adzuna_app_key = os.environ.get("ADZUNA_APP_KEY", "")
adzuna_client = AdzunaClient(adzuna_app_id, adzuna_app_key) if adzuna_app_id and adzuna_app_key else None

# ============= AUTH ROUTES =============

@api_router.post("/auth/signup")
async def signup(user_data: UserCreate):
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = hash_password(user_data.password)
    user = User(
        email=user_data.email,
        full_name=user_data.full_name
    )
    user_dict = user.dict()
    user_dict["password_hash"] = hashed_password
    
    await db.users.insert_one(user_dict)
    
    # Create wallet
    wallet = Wallet(user_id=user.id)
    await db.wallets.insert_one(wallet.dict())
    
    access_token = create_access_token(data={"sub": user.id})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "tier": user.tier,
            "referral_code": user.referral_code
        }
    }

@api_router.post("/auth/login")
async def login(credentials: UserLogin):
    user = await db.users.find_one({"email": credentials.email})
    if not user or not verify_password(credentials.password, user.get("password_hash", "")):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    access_token = create_access_token(data={"sub": user["id"]})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "email": user["email"],
            "full_name": user["full_name"],
            "tier": user["tier"],
            "referral_code": user["referral_code"]
        }
    }

@api_router.get("/auth/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return {
        "id": current_user["id"],
        "email": current_user["email"],
        "full_name": current_user["full_name"],
        "tier": current_user["tier"],
        "referral_code": current_user["referral_code"],
        "skills": current_user.get("skills", []),
        "location": current_user.get("location"),
        "bio": current_user.get("bio"),
        "avatar": current_user.get("avatar")
    }

@api_router.put("/auth/profile")
async def update_profile(profile: UserProfile, current_user: dict = Depends(get_current_user)):
    update_data = {k: v for k, v in profile.dict().items() if v is not None}
    if update_data:
        await db.users.update_one({"id": current_user["id"]}, {"$set": update_data})
    return {"message": "Profile updated successfully"}

# ============= JOB ROUTES =============

def parse_adzuna_job(job_data: dict) -> dict:
    """Convert Adzuna job data to our format"""
    company_name = job_data.get('company', {}).get('display_name', 'Unknown Company')
    location_data = job_data.get('location', {})
    location_str = location_data.get('display_name', 'Remote')
    
    # Extract salary information
    salary_min = job_data.get('salary_min')
    salary_max = job_data.get('salary_max')
    if salary_min and salary_max:
        pay_rate = f"${int(salary_min):,} - ${int(salary_max):,}/year"
    elif salary_min:
        pay_rate = f"${int(salary_min):,}+/year"
    else:
        pay_rate = "Competitive"
    
    # Determine job source based on redirect URL or category
    redirect_url = job_data.get('redirect_url', '')
    if 'indeed' in redirect_url.lower():
        source = 'indeed'
    elif 'linkedin' in redirect_url.lower():
        source = 'linkedin'
    elif 'monster' in redirect_url.lower():
        source = 'upwork'  # Map to available sources
    else:
        source = 'indeed'  # Default to indeed
    
    # Extract skills from category or title (basic extraction)
    title = job_data.get('title', '')
    skills = []
    skill_keywords = ['Python', 'JavaScript', 'React', 'Node.js', 'AWS', 'Docker', 'SQL', 'MongoDB']
    for keyword in skill_keywords:
        if keyword.lower() in title.lower():
            skills.append(keyword)
    
    return {
        "id": str(job_data.get('id', uuid.uuid4())),
        "title": job_data.get('title', 'Untitled Position'),
        "company": company_name,
        "source": source,
        "description": job_data.get('description', 'No description available')[:500],  # Limit length
        "pay_rate": pay_rate,
        "skills": skills,
        "location": location_str.split(',')[0] if ',' in location_str else location_str,
        "job_type": job_data.get('contract_type', 'permanent'),
        "remote": 'remote' in location_str.lower() or 'remote' in title.lower(),
        "posted_date": datetime.utcnow(),
        "visible_to_free": True,
        "external_url": redirect_url
    }

@api_router.get("/jobs")
async def get_jobs(
    search: Optional[str] = None,
    source: Optional[JobSource] = None,
    job_type: Optional[str] = None,
    remote: Optional[bool] = None,
    location: Optional[str] = None,
    page: int = 1,
    current_user: dict = Depends(get_current_user)
):
    try:
        # Use Adzuna API if available
        if adzuna_client:
            search_query = search or "software developer"  # Default search
            location_query = location
            
            logger.info(f"Fetching jobs from Adzuna API: query='{search_query}', location='{location_query}'")
            
            # Fetch from Adzuna
            adzuna_response = await adzuna_client.search_jobs(
                country="us",
                search_query=search_query,
                location=location_query,
                page=page,
                results_per_page=20
            )
            
            jobs = []
            for job_data in adzuna_response.get('results', []):
                try:
                    parsed_job = parse_adzuna_job(job_data)
                    
                    # Apply filters
                    if source and parsed_job['source'] != source:
                        continue
                    if job_type and parsed_job['job_type'] != job_type:
                        continue
                    if remote is not None and parsed_job['remote'] != remote:
                        continue
                    
                    jobs.append(parsed_job)
                except Exception as e:
                    logger.error(f"Error parsing Adzuna job: {str(e)}")
                    continue
            
            total = adzuna_response.get('count', len(jobs))
            logger.info(f"Successfully fetched {len(jobs)} jobs from Adzuna (total available: {total})")
            
            return {"jobs": jobs, "total": total, "page": page}
        else:
            # Fallback to mock data if Adzuna not configured
            logger.warning("Adzuna API not configured, using fallback mock data")
            return get_mock_jobs(search, source, job_type, remote, current_user)
        
    except Exception as e:
        logger.error(f"Error fetching jobs from Adzuna: {str(e)}")
        # Fallback to mock on error
        return get_mock_jobs(search, source, job_type, remote, current_user)

def get_mock_jobs(search, source, job_type, remote, current_user):
    """Fallback mock job data"""
    jobs = generate_mock_jobs(20)
    
    if current_user["tier"] == UserTier.FREE:
        jobs = [j for j in jobs if j.get("visible_to_free", True)]
    if search:
        search_lower = search.lower()
        jobs = [j for j in jobs if search_lower in j["title"].lower()]
    if source:
        jobs = [j for j in jobs if j["source"] == source]
    if job_type:
        jobs = [j for j in jobs if j["job_type"] == job_type]
    if remote is not None:
        jobs = [j for j in jobs if j["remote"] == remote]
    
    return {"jobs": jobs, "total": len(jobs), "page": 1}

def generate_mock_jobs(count: int = 20) -> List[Dict]:
    """Generate mock jobs as fallback"""
    job_titles = [
        "Software Engineer", "Full Stack Developer", "Product Manager",
        "UX Designer", "Data Analyst", "DevOps Engineer"
    ]
    companies = ["TechCorp", "InnovateLabs", "DataWorks"]
    
    jobs = []
    for i in range(count):
        job = {
            "id": str(uuid.uuid4()),
            "title": random.choice(job_titles),
            "company": random.choice(companies),
            "source": "indeed",
            "description": "Exciting opportunity to join our team.",
            "pay_rate": f"${random.randint(80, 140)}k/year",
            "skills": ["Python", "JavaScript"],
            "location": random.choice(["Remote", "New York", "San Francisco"]),
            "job_type": "full-time",
            "remote": random.random() > 0.5,
            "posted_date": datetime.utcnow(),
            "visible_to_free": True
        }
        jobs.append(job)
    return jobs

@api_router.post("/jobs/{job_id}/apply")
async def apply_to_job(job_id: str, notes: Optional[str] = None, current_user: dict = Depends(get_current_user)):
    existing = await db.job_applications.find_one({"user_id": current_user["id"], "job_id": job_id})
    if existing:
        raise HTTPException(status_code=400, detail="Already applied to this job")
    
    application = JobApplication(
        user_id=current_user["id"],
        job_id=job_id,
        notes=notes
    )
    await db.job_applications.insert_one(application.dict())
    
    # Award reward points
    reward = RewardActivity(
        user_id=current_user["id"],
        activity_type="job_apply",
        points_earned=10,
        description=f"Applied to job: {job_id}"
    )
    await db.reward_activities.insert_one(reward.dict())
    await db.wallets.update_one({"user_id": current_user["id"]}, {"$inc": {"reward_points": 10}})
    
    return {"message": "Application submitted successfully", "application_id": application.id}

@api_router.get("/jobs/applications")
async def get_my_applications(current_user: dict = Depends(get_current_user)):
    applications = await db.job_applications.find({"user_id": current_user["id"]}).to_list(100)
    return {"applications": applications}

# ============= WALLET ROUTES =============

@api_router.get("/wallet")
async def get_wallet(current_user: dict = Depends(get_current_user)):
    wallet = await db.wallets.find_one({"user_id": current_user["id"]})
    if not wallet:
        wallet = Wallet(user_id=current_user["id"])
        await db.wallets.insert_one(wallet.dict())
    return wallet

@api_router.post("/wallet/deposit")
async def deposit_funds(amount: float, current_user: dict = Depends(get_current_user)):
    if amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")
    
    await db.wallets.update_one(
        {"user_id": current_user["id"]},
        {"$inc": {"fiat_balance": amount}}
    )
    
    transaction = WalletTransaction(
        user_id=current_user["id"],
        type="deposit",
        amount=amount,
        description="Wallet deposit"
    )
    await db.wallet_transactions.insert_one(transaction.dict())
    
    return {"message": "Deposit successful", "new_balance": (await db.wallets.find_one({"user_id": current_user["id"]}))["fiat_balance"]}

@api_router.get("/wallet/transactions")
async def get_wallet_transactions(current_user: dict = Depends(get_current_user)):
    transactions = await db.wallet_transactions.find({"user_id": current_user["id"]}).sort("timestamp", -1).to_list(50)
    return {"transactions": transactions}

# ============= REWARDS ROUTES =============

@api_router.get("/rewards")
async def get_rewards(current_user: dict = Depends(get_current_user)):
    activities = await db.reward_activities.find({"user_id": current_user["id"]}).sort("timestamp", -1).to_list(50)
    wallet = await db.wallets.find_one({"user_id": current_user["id"]})
    return {
        "total_points": wallet.get("reward_points", 0),
        "activities": activities
    }

@api_router.post("/rewards/redeem")
async def redeem_rewards(points: int, current_user: dict = Depends(get_current_user)):
    wallet = await db.wallets.find_one({"user_id": current_user["id"]})
    current_points = wallet.get("reward_points", 0)
    
    if current_points < points:
        raise HTTPException(status_code=400, detail="Insufficient reward points")
    
    fiat_value = points / 100
    
    await db.wallets.update_one(
        {"user_id": current_user["id"]},
        {
            "$inc": {"reward_points": -points, "fiat_balance": fiat_value}
        }
    )
    
    return {"message": f"Redeemed {points} points for ${fiat_value:.2f}"}

# ============= REFERRAL ROUTES =============

@api_router.post("/referrals/apply")
async def apply_referral_code(referral_code: str, current_user: dict = Depends(get_current_user)):
    if current_user.get("referred_by"):
        raise HTTPException(status_code=400, detail="Referral code already applied")
    
    referrer = await db.users.find_one({"referral_code": referral_code})
    if not referrer:
        raise HTTPException(status_code=404, detail="Invalid referral code")
    
    if referrer["id"] == current_user["id"]:
        raise HTTPException(status_code=400, detail="Cannot use your own referral code")
    
    await db.users.update_one({"id": current_user["id"]}, {"$set": {"referred_by": referrer["id"]}})
    
    referral = Referral(
        referrer_id=referrer["id"],
        referee_id=current_user["id"],
        bonus_earned=10.0,
        status="completed"
    )
    await db.referrals.insert_one(referral.dict())
    
    await db.wallets.update_one({"user_id": referrer["id"]}, {"$inc": {"fiat_balance": 10.0, "reward_points": 100}})
    
    return {"message": "Referral code applied! Referrer received bonus."}

@api_router.get("/referrals/my-referrals")
async def get_my_referrals(current_user: dict = Depends(get_current_user)):
    referrals = await db.referrals.find({"referrer_id": current_user["id"]}).to_list(100)
    total_earned = sum([r.get("bonus_earned", 0) for r in referrals])
    return {"referrals": referrals, "total_earned": total_earned, "referral_code": current_user["referral_code"]}

# ============= SUBSCRIPTION ROUTES =============

@api_router.post("/subscription/upgrade-to-pro")
async def upgrade_to_pro(current_user: dict = Depends(get_current_user)):
    if current_user["tier"] == UserTier.PRO:
        raise HTTPException(status_code=400, detail="Already a Pro member")
    
    wallet = await db.wallets.find_one({"user_id": current_user["id"]})
    if wallet["fiat_balance"] < 9.99:
        raise HTTPException(status_code=400, detail="Insufficient balance. Pro membership costs $9.99/month")
    
    await db.users.update_one({"id": current_user["id"]}, {"$set": {"tier": UserTier.PRO}})
    await db.wallets.update_one({"user_id": current_user["id"]}, {"$inc": {"fiat_balance": -9.99}})
    
    return {"message": "Successfully upgraded to Pro!"}

# Include router
app.include_router(api_router)

# CORS Configuration
ALLOWED_ORIGINS = os.environ.get("ALLOWED_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=ALLOWED_ORIGINS if os.environ.get("ENVIRONMENT") == "production" else ["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
