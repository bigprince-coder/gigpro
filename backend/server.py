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
    description="Multi-service platform API for gig jobs, crypto trading, and flight booking",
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

class TransactionType(str, Enum):
    BUY = "buy"
    SELL = "sell"
    DEPOSIT = "deposit"
    WITHDRAW = "withdraw"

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
    ai_score: Optional[float] = None  # AI match score for user
    visible_to_free: bool = True  # Admin can control visibility

class JobApplication(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    job_id: str
    status: str = "applied"  # applied, interviewing, rejected, accepted
    applied_at: datetime = Field(default_factory=datetime.utcnow)
    notes: Optional[str] = None

# Crypto Models
class CryptoAsset(BaseModel):
    symbol: str
    name: str
    current_price: float
    change_24h: float

class CryptoTransaction(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    type: TransactionType
    asset: str  # BTC, ETH, SOL, etc.
    amount: float
    price: float
    total: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class CryptoPortfolio(BaseModel):
    user_id: str
    holdings: Dict[str, float] = {}  # {asset: amount}
    total_value: float = 0.0

# Flight Models
class FlightSearch(BaseModel):
    origin: str
    destination: str
    departure_date: str
    return_date: Optional[str] = None
    passengers: int = 1

class Flight(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    airline: str
    flight_number: str
    origin: str
    destination: str
    departure_time: str
    arrival_time: str
    duration: str
    price: float
    stops: int = 0

class FlightBooking(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    flight: Flight
    passengers: int
    total_price: float
    booking_date: datetime = Field(default_factory=datetime.utcnow)
    status: str = "confirmed"

# Wallet Models
class Wallet(BaseModel):
    user_id: str
    fiat_balance: float = 0.0
    crypto_holdings: Dict[str, float] = {}
    reward_points: int = 0
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class WalletTransaction(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    type: str  # deposit, withdrawal, purchase, reward
    amount: float
    description: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class DepositRequest(BaseModel):
    amount: float

class TradeRequest(BaseModel):
    asset: str
    type: TransactionType
    amount: float

class BookFlightRequest(BaseModel):
    flight_id: str
    passengers: int

class RedeemRequest(BaseModel):
    points: int

class ReferralRequest(BaseModel):
    referral_code: str

# Rewards Models
class RewardActivity(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    activity_type: str  # job_apply, crypto_trade, flight_booking, referral
    points_earned: int
    description: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class Referral(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    referrer_id: str
    referee_id: str
    bonus_earned: float = 0.0
    status: str = "pending"  # pending, completed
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

# ============= AUTH ROUTES =============

@api_router.post("/auth/signup")
async def signup(user_data: UserCreate):
    # Check if user exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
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
    
    # Create access token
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

# Mock job data generator
def generate_mock_jobs(count: int = 20) -> List[Dict]:
    job_titles = [
        "Senior Software Engineer", "Full Stack Developer", "Data Scientist",
        "Product Manager", "UX/UI Designer", "DevOps Engineer",
        "Mobile App Developer", "Content Writer", "Digital Marketing Specialist",
        "Graphic Designer", "Virtual Assistant", "Customer Support Rep",
        "Sales Representative", "Business Analyst", "Project Manager"
    ]
    companies = ["TechCorp", "InnovateLabs", "DataWorks", "CloudSystems", "AgileTeam", 
                 "StartupHub", "Digital Solutions", "Global Services", "CreativeMind", "ProConsulting"]
    sources = [JobSource.LINKEDIN, JobSource.UPWORK, JobSource.FIVERR, 
               JobSource.INDEED, JobSource.TOTALJOBS, JobSource.CVLIBRARY]
    job_types = ["full-time", "part-time", "contract", "freelance"]
    locations = ["Remote", "New York", "London", "San Francisco", "Berlin", "Toronto", "Sydney"]
    skills_pool = ["Python", "JavaScript", "React", "Node.js", "AWS", "Docker", 
                   "SQL", "MongoDB", "TypeScript", "Java", "C++", "Go"]
    
    jobs = []
    for i in range(count):
        job_skills = random.sample(skills_pool, k=random.randint(2, 5))
        job = {
            "id": str(uuid.uuid4()),
            "title": random.choice(job_titles),
            "company": random.choice(companies),
            "source": random.choice(sources),
            "description": f"We are looking for a talented professional to join our team. This is an exciting opportunity to work on cutting-edge projects.",
            "pay_rate": f"${random.randint(50, 200)}/hr" if random.random() > 0.5 else f"${random.randint(60, 150)}k/year",
            "skills": job_skills,
            "location": random.choice(locations),
            "job_type": random.choice(job_types),
            "remote": random.random() > 0.3,
            "posted_date": datetime.utcnow(),
            "visible_to_free": random.random() > 0.2  # 80% visible to free users
        }
        jobs.append(job)
    return jobs

@api_router.get("/jobs")
async def get_jobs(
    search: Optional[str] = None,
    source: Optional[JobSource] = None,
    job_type: Optional[str] = None,
    remote: Optional[bool] = None,
    current_user: dict = Depends(get_current_user)
):
    # Generate mock jobs (in production, fetch from DB)
    jobs = generate_mock_jobs(30)
    
    # Filter based on user tier
    if current_user["tier"] == UserTier.FREE:
        jobs = [j for j in jobs if j["visible_to_free"]]
    
    # Apply filters
    if search:
        search_lower = search.lower()
        jobs = [j for j in jobs if search_lower in j["title"].lower() or search_lower in j["description"].lower()]
    if source:
        jobs = [j for j in jobs if j["source"] == source]
    if job_type:
        jobs = [j for j in jobs if j["job_type"] == job_type]
    if remote is not None:
        jobs = [j for j in jobs if j["remote"] == remote]
    
    return {"jobs": jobs, "total": len(jobs)}

@api_router.post("/jobs/{job_id}/apply")
async def apply_to_job(job_id: str, notes: Optional[str] = None, current_user: dict = Depends(get_current_user)):
    # Check if already applied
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
    applications = await db.job_applications.find({"user_id": current_user["id"]}, {"_id": 0}).to_list(100)
    return {"applications": applications}

# ============= CRYPTO ROUTES =============

# Mock crypto prices
MOCK_CRYPTO_PRICES = {
    "BTC": {"name": "Bitcoin", "price": 45000.00, "change_24h": 2.5},
    "ETH": {"name": "Ethereum", "price": 3200.00, "change_24h": 3.2},
    "SOL": {"name": "Solana", "price": 98.50, "change_24h": -1.8},
    "BNB": {"name": "Binance Coin", "price": 320.00, "change_24h": 1.2},
    "ADA": {"name": "Cardano", "price": 0.58, "change_24h": 0.8},
    "MATIC": {"name": "Polygon", "price": 0.92, "change_24h": 4.1}
}

@api_router.get("/crypto/prices")
async def get_crypto_prices():
    assets = []
    for symbol, data in MOCK_CRYPTO_PRICES.items():
        assets.append({
            "symbol": symbol,
            "name": data["name"],
            "current_price": data["price"] * random.uniform(0.98, 1.02),  # Add some variance
            "change_24h": data["change_24h"] + random.uniform(-0.5, 0.5)
        })
    return {"assets": assets}

@api_router.get("/crypto/portfolio")
async def get_crypto_portfolio(current_user: dict = Depends(get_current_user)):
    wallet = await db.wallets.find_one({"user_id": current_user["id"]})
    if not wallet:
        return {"holdings": {}, "total_value": 0.0}
    
    holdings = wallet.get("crypto_holdings", {})
    total_value = 0.0
    for asset, amount in holdings.items():
        if asset in MOCK_CRYPTO_PRICES:
            total_value += amount * MOCK_CRYPTO_PRICES[asset]["price"]
    
    return {"holdings": holdings, "total_value": total_value}

@api_router.post("/crypto/trade")
async def execute_trade(
    trade_request: TradeRequest,
    current_user: dict = Depends(get_current_user)
):
    if trade_request.asset not in MOCK_CRYPTO_PRICES:
        raise HTTPException(status_code=400, detail="Invalid asset")
    
    price = MOCK_CRYPTO_PRICES[trade_request.asset]["price"]
    total = trade_request.amount * price
    
    wallet = await db.wallets.find_one({"user_id": current_user["id"]})
    
    if trade_request.type == TransactionType.BUY:
        if wallet["fiat_balance"] < total:
            raise HTTPException(status_code=400, detail="Insufficient balance")
        
        # Update wallet
        new_holdings = wallet.get("crypto_holdings", {})
        new_holdings[trade_request.asset] = new_holdings.get(trade_request.asset, 0) + trade_request.amount
        await db.wallets.update_one(
            {"user_id": current_user["id"]},
            {
                "$set": {"crypto_holdings": new_holdings},
                "$inc": {"fiat_balance": -total}
            }
        )
    elif trade_request.type == TransactionType.SELL:
        holdings = wallet.get("crypto_holdings", {})
        if holdings.get(trade_request.asset, 0) < trade_request.amount:
            raise HTTPException(status_code=400, detail="Insufficient crypto balance")
        
        # Update wallet
        holdings[trade_request.asset] -= trade_request.amount
        if holdings[trade_request.asset] == 0:
            del holdings[trade_request.asset]
        await db.wallets.update_one(
            {"user_id": current_user["id"]},
            {
                "$set": {"crypto_holdings": holdings},
                "$inc": {"fiat_balance": total}
            }
        )
    
    # Record transaction
    transaction = CryptoTransaction(
        user_id=current_user["id"],
        type=trade_request.type,
        asset=trade_request.asset,
        amount=trade_request.amount,
        price=price,
        total=total
    )
    await db.crypto_transactions.insert_one(transaction.dict())
    
    # Award points
    points = 5
    await db.wallets.update_one({"user_id": current_user["id"]}, {"$inc": {"reward_points": points}})
    
    return {"message": "Trade executed successfully", "transaction_id": transaction.id}

@api_router.get("/crypto/transactions")
async def get_crypto_transactions(current_user: dict = Depends(get_current_user)):
    transactions = await db.crypto_transactions.find({"user_id": current_user["id"]}, {"_id": 0}).sort("timestamp", -1).to_list(50)
    return {"transactions": transactions}

# ============= FLIGHT ROUTES =============

def generate_mock_flights(origin: str, destination: str) -> List[Dict]:
    airlines = ["United", "Delta", "American", "British Airways", "Lufthansa", "Emirates"]
    flights = []
    for i in range(10):
        departure_hour = random.randint(6, 22)
        duration_hours = random.randint(2, 12)
        flight = {
            "id": str(uuid.uuid4()),
            "airline": random.choice(airlines),
            "flight_number": f"{random.choice(['UA', 'DL', 'AA', 'BA'])}{random.randint(100, 999)}",
            "origin": origin,
            "destination": destination,
            "departure_time": f"{departure_hour:02d}:{random.randint(0, 59):02d}",
            "arrival_time": f"{(departure_hour + duration_hours) % 24:02d}:{random.randint(0, 59):02d}",
            "duration": f"{duration_hours}h {random.randint(0, 59)}m",
            "price": round(random.uniform(200, 1500), 2),
            "stops": random.choice([0, 1, 2])
        }
        flights.append(flight)
    return flights

@api_router.post("/flights/search")
async def search_flights(search: FlightSearch):
    flights = generate_mock_flights(search.origin, search.destination)
    return {"flights": flights, "total": len(flights)}

@api_router.post("/flights/book")
async def book_flight(
    booking_request: BookFlightRequest,
    current_user: dict = Depends(get_current_user)
):
    # In real app, would fetch actual flight data
    # Mock flight for demo
    mock_flight = Flight(
        id=booking_request.flight_id,
        airline="Mock Airline",
        flight_number="MA123",
        origin="NYC",
        destination="LAX",
        departure_time="10:00",
        arrival_time="14:00",
        duration="4h 0m",
        price=350.00,
        stops=0
    )
    
    total_price = mock_flight.price * booking_request.passengers
    
    # Check wallet balance
    wallet = await db.wallets.find_one({"user_id": current_user["id"]})
    if wallet["fiat_balance"] < total_price:
        raise HTTPException(status_code=400, detail="Insufficient balance")
    
    # Create booking
    booking = FlightBooking(
        user_id=current_user["id"],
        flight=mock_flight,
        passengers=booking_request.passengers,
        total_price=total_price
    )
    await db.flight_bookings.insert_one(booking.dict())
    
    # Deduct from wallet
    await db.wallets.update_one({"user_id": current_user["id"]}, {"$inc": {"fiat_balance": -total_price, "reward_points": 20}})
    
    return {"message": "Flight booked successfully", "booking_id": booking.id}

@api_router.get("/flights/bookings")
async def get_my_bookings(current_user: dict = Depends(get_current_user)):
    bookings = await db.flight_bookings.find({"user_id": current_user["id"]}, {"_id": 0}).to_list(50)
    return {"bookings": bookings}

# ============= WALLET ROUTES =============

@api_router.get("/wallet")
async def get_wallet(current_user: dict = Depends(get_current_user)):
    wallet = await db.wallets.find_one({"user_id": current_user["id"]}, {"_id": 0})
    if not wallet:
        # Create wallet if doesn't exist
        wallet = Wallet(user_id=current_user["id"])
        await db.wallets.insert_one(wallet.dict())
        wallet = wallet.dict()
    return wallet

@api_router.post("/wallet/deposit")
async def deposit_funds(deposit_request: DepositRequest, current_user: dict = Depends(get_current_user)):
    if deposit_request.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")
    
    await db.wallets.update_one(
        {"user_id": current_user["id"]},
        {"$inc": {"fiat_balance": deposit_request.amount}}
    )
    
    # Record transaction
    transaction = WalletTransaction(
        user_id=current_user["id"],
        type="deposit",
        amount=deposit_request.amount,
        description="Wallet deposit"
    )
    await db.wallet_transactions.insert_one(transaction.dict())
    
    return {"message": "Deposit successful", "new_balance": (await db.wallets.find_one({"user_id": current_user["id"]}))["fiat_balance"]}

@api_router.get("/wallet/transactions")
async def get_wallet_transactions(current_user: dict = Depends(get_current_user)):
    transactions = await db.wallet_transactions.find({"user_id": current_user["id"]}, {"_id": 0}).sort("timestamp", -1).to_list(50)
    return {"transactions": transactions}

# ============= REWARDS ROUTES =============

@api_router.get("/rewards")
async def get_rewards(current_user: dict = Depends(get_current_user)):
    activities = await db.reward_activities.find({"user_id": current_user["id"]}, {"_id": 0}).sort("timestamp", -1).to_list(50)
    wallet = await db.wallets.find_one({"user_id": current_user["id"]})
    return {
        "total_points": wallet.get("reward_points", 0),
        "activities": activities
    }

@api_router.post("/rewards/redeem")
async def redeem_rewards(redeem_request: RedeemRequest, current_user: dict = Depends(get_current_user)):
    wallet = await db.wallets.find_one({"user_id": current_user["id"]})
    current_points = wallet.get("reward_points", 0)
    
    if current_points < redeem_request.points:
        raise HTTPException(status_code=400, detail="Insufficient reward points")
    
    # Convert points to fiat (e.g., 100 points = $1)
    fiat_value = redeem_request.points / 100
    
    await db.wallets.update_one(
        {"user_id": current_user["id"]},
        {
            "$inc": {"reward_points": -redeem_request.points, "fiat_balance": fiat_value}
        }
    )
    
    return {"message": f"Redeemed {redeem_request.points} points for ${fiat_value:.2f}"}

# ============= REFERRAL ROUTES =============

@api_router.post("/referrals/apply")
async def apply_referral_code(referral_request: ReferralRequest, current_user: dict = Depends(get_current_user)):
    if current_user.get("referred_by"):
        raise HTTPException(status_code=400, detail="Referral code already applied")
    
    referrer = await db.users.find_one({"referral_code": referral_request.referral_code})
    if not referrer:
        raise HTTPException(status_code=404, detail="Invalid referral code")
    
    if referrer["id"] == current_user["id"]:
        raise HTTPException(status_code=400, detail="Cannot use your own referral code")
    
    # Update user
    await db.users.update_one({"id": current_user["id"]}, {"$set": {"referred_by": referrer["id"]}})
    
    # Create referral record
    referral = Referral(
        referrer_id=referrer["id"],
        referee_id=current_user["id"],
        bonus_earned=10.0,
        status="completed"
    )
    await db.referrals.insert_one(referral.dict())
    
    # Award bonus
    await db.wallets.update_one({"user_id": referrer["id"]}, {"$inc": {"fiat_balance": 10.0, "reward_points": 100}})
    
    return {"message": "Referral code applied! Referrer received bonus."}

@api_router.get("/referrals/my-referrals")
async def get_my_referrals(current_user: dict = Depends(get_current_user)):
    referrals = await db.referrals.find({"referrer_id": current_user["id"]}, {"_id": 0}).to_list(100)
    total_earned = sum([r.get("bonus_earned", 0) for r in referrals])
    return {"referrals": referrals, "total_earned": total_earned, "referral_code": current_user["referral_code"]}

# ============= SUBSCRIPTION ROUTES =============

@api_router.post("/subscription/upgrade-to-pro")
async def upgrade_to_pro(current_user: dict = Depends(get_current_user)):
    if current_user["tier"] == UserTier.PRO:
        raise HTTPException(status_code=400, detail="Already a Pro member")
    
    # Check wallet balance (Pro costs $9.99/month)
    wallet = await db.wallets.find_one({"user_id": current_user["id"]})
    if wallet["fiat_balance"] < 9.99:
        raise HTTPException(status_code=400, detail="Insufficient balance. Pro membership costs $9.99/month")
    
    # Upgrade user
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
