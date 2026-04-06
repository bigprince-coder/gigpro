# GigPro - Multi-Service Mobile Application

## 🎯 Overview

GigPro is a comprehensive cross-platform mobile application that combines financial services, lifestyle services, and a gig-jobs marketplace under a single user account. Built with React Native (Expo) and FastAPI, it provides a seamless experience for freelancers, gig workers, and professionals.

## ✨ Key Features

### 1. **Gig Jobs Aggregation** 🎯
- Aggregated job listings from 6 major sources:
  - LinkedIn
  - Upwork
  - Fiverr
  - Indeed
  - Totaljobs
  - CV-Library
- Advanced search and filtering
- Skills-based matching
- One-click job applications
- Application tracking
- Earn 10 reward points per application

### 2. **Cryptocurrency Trading** 💰
- Trade 6 major cryptocurrencies:
  - Bitcoin (BTC)
  - Ethereum (ETH)
  - Solana (SOL)
  - Binance Coin (BNB)
  - Cardano (ADA)
  - Polygon (MATIC)
- Live price feeds (mock data)
- Buy/Sell functionality
- Portfolio tracking
- Transaction history
- Earn 5 reward points per trade

### 3. **Flight Booking** ✈️
- Search flights by route
- Mock flight data from major airlines
- Real-time availability
- Booking management
- Price comparison
- Earn 20 reward points per booking

### 4. **Multi-Asset Digital Wallet** 💳
- Fiat currency balance
- Cryptocurrency holdings
- Reward points system
- Instant deposits
- Transaction history
- Secure wallet management

### 5. **Unified Rewards Program** ⭐
- Earn points across all activities:
  - Job applications: 10 points
  - Crypto trades: 5 points
  - Flight bookings: 20 points
- Redeem points: 100 points = $1.00
- Automatic tracking
- Reward history

### 6. **Referral System** 🤝
- Unique referral code for each user
- Share via any platform
- Referrer receives:
  - $10 cash bonus
  - 100 reward points
- Track all referrals
- Automatic bonus distribution

### 7. **Subscription Tiers** 👑
- **Free Tier:**
  - Access to 80% of jobs
  - All crypto trading features
  - Full flight booking
  - Basic rewards
- **Pro Tier ($9.99/month):**
  - Access to 100% of jobs
  - Priority listings
  - Enhanced rewards
  - Premium badge
  - Advanced analytics

## 🏗️ Technology Stack

### Frontend
- **Framework:** Expo / React Native
- **Language:** TypeScript
- **Navigation:** Expo Router (file-based)
- **State Management:** React Context + AsyncStorage
- **UI Components:** React Native Elements, Ionicons
- **API Client:** Axios
- **Query Management:** TanStack Query

### Backend
- **Framework:** FastAPI
- **Language:** Python 3.11
- **Database:** MongoDB
- **Authentication:** JWT + bcrypt
- **API Design:** RESTful

## 📁 Project Structure

```
/app
├── backend/
│   ├── server.py          # Main FastAPI application with all modules
│   ├── requirements.txt   # Python dependencies
│   └── .env              # Environment variables
├── frontend/
│   ├── app/
│   │   ├── (auth)/       # Authentication screens
│   │   │   ├── login.tsx
│   │   │   └── signup.tsx
│   │   ├── (tabs)/       # Main app screens
│   │   │   ├── jobs.tsx
│   │   │   ├── crypto.tsx
│   │   │   ├── flights.tsx
│   │   │   ├── wallet.tsx
│   │   │   └── profile.tsx
│   │   ├── _layout.tsx   # Root layout
│   │   └── index.tsx     # Entry point
│   ├── contexts/
│   │   └── AuthContext.tsx  # Authentication context
│   ├── package.json
│   └── .env
└── memory/
    └── test_credentials.md
```

## 🔐 API Endpoints

### Authentication
- `POST /api/auth/signup` - Create new account
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user
- `PUT /api/auth/profile` - Update profile

### Jobs
- `GET /api/jobs` - List jobs (with filters)
- `POST /api/jobs/{job_id}/apply` - Apply to job
- `GET /api/jobs/applications` - Get user applications

### Crypto
- `GET /api/crypto/prices` - Get asset prices
- `GET /api/crypto/portfolio` - Get user portfolio
- `POST /api/crypto/trade` - Execute trade
- `GET /api/crypto/transactions` - Get trade history

### Flights
- `POST /api/flights/search` - Search flights
- `POST /api/flights/book` - Book flight
- `GET /api/flights/bookings` - Get user bookings

### Wallet
- `GET /api/wallet` - Get wallet details
- `POST /api/wallet/deposit` - Deposit funds
- `GET /api/wallet/transactions` - Get transactions

### Rewards
- `GET /api/rewards` - Get rewards summary
- `POST /api/rewards/redeem` - Redeem points

### Referrals
- `POST /api/referrals/apply` - Apply referral code
- `GET /api/referrals/my-referrals` - Get referral stats

### Subscription
- `POST /api/subscription/upgrade-to-pro` - Upgrade to Pro

## 🚀 Getting Started

### Prerequisites
- Node.js 18+
- Python 3.11+
- MongoDB
- Expo CLI

### Installation

1. **Backend Setup:**
```bash
cd /app/backend
pip install -r requirements.txt
python server.py
```

2. **Frontend Setup:**
```bash
cd /app/frontend
yarn install
expo start
```

### Environment Variables

**Backend (.env):**
```
MONGO_URL=mongodb://localhost:27017
DB_NAME=gigpro
SECRET_KEY=your-secret-key-here
```

**Frontend (.env):**
```
EXPO_PUBLIC_BACKEND_URL=http://your-backend-url
```

## 👥 Test Accounts

### Free User
- Email: `test@gigpro.com`
- Password: `password123`

### Pro User (after upgrade)
- Email: `pro@gigpro.com`
- Password: `password123`

## 🎨 Design System

### Colors
- **Primary:** #6366f1 (Indigo)
- **Success:** #10b981 (Green)
- **Danger:** #ef4444 (Red)
- **Warning:** #fbbf24 (Amber)
- **Background:** #0f172a (Dark Blue)
- **Card:** #1e293b (Slate)
- **Text Primary:** #ffffff (White)
- **Text Secondary:** #94a3b8 (Gray)

### Typography
- **Headers:** 24-32px, Bold
- **Body:** 14-16px, Regular
- **Captions:** 12-14px, Regular

## 📱 User Flow

1. **Onboarding:**
   - User lands on login screen
   - Can sign up or login
   - Gets unique referral code on signup

2. **Main App:**
   - 5 tabs: Jobs, Crypto, Flights, Wallet, Profile
   - Jobs tab is default home

3. **Jobs Discovery:**
   - Browse aggregated listings
   - Filter by source, type, remote
   - Search by keywords
   - Apply with one click
   - Earn 10 reward points

4. **Crypto Trading:**
   - View live prices
   - Buy/sell crypto
   - Track portfolio
   - Earn 5 points per trade

5. **Flight Booking:**
   - Search by route
   - Compare prices
   - Book with wallet balance
   - Earn 20 points per booking

6. **Wallet Management:**
   - View total balance
   - See reward points
   - Deposit funds
   - Redeem points for cash

7. **Profile & Settings:**
   - View profile info
   - Share referral code
   - Apply referral codes
   - Upgrade to Pro
   - Logout

## 🎯 Revenue Model

1. **Freemium Subscriptions:** Free tier with Pro upgrade at $9.99/month
2. **Transaction Fees:** Small fees on crypto trades and flight bookings
3. **Referral Commissions:** Partnership commissions from job platforms
4. **Premium Placements:** Featured job listings for employers
5. **Affiliate Partnerships:** Commission from successful job placements

## 🔒 Security Features

- **Password Hashing:** bcrypt with salt
- **JWT Authentication:** Secure token-based auth
- **Token Expiration:** 30-day expiry
- **Secure Storage:** AsyncStorage for mobile
- **HTTPS Only:** Enforced in production
- **CORS Protection:** Configured for specific origins

## 📊 Data Models

### User
- id, email, password_hash, full_name
- tier (free/pro)
- referral_code, referred_by
- skills, location, bio, avatar
- created_at

### Job
- id, title, company, source
- description, pay_rate, skills
- location, job_type, remote
- posted_date, visible_to_free

### Wallet
- user_id, fiat_balance
- crypto_holdings, reward_points
- updated_at

### Transaction
- id, user_id, type, amount
- description, timestamp

### Referral
- id, referrer_id, referee_id
- bonus_earned, status, created_at

## 🧪 Testing

### Backend Testing
```bash
# Run backend tests
python -m pytest tests/

# Or use curl for manual testing
curl -X POST http://localhost:8001/api/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123","full_name":"Test User"}'
```

### Frontend Testing
- Expo Go app for mobile testing
- Web preview for quick testing
- Device simulators (iOS/Android)

## 🚀 Deployment

### Backend (Railway/Heroku/DigitalOcean)
1. Set environment variables
2. Deploy FastAPI app
3. Connect MongoDB
4. Configure CORS

### Frontend (Expo)
1. Build for iOS: `eas build --platform ios`
2. Build for Android: `eas build --platform android`
3. Submit to App Store / Play Store

## 🔮 Future Enhancements

### Phase 2 (AI Features)
- AI-powered job matching
- Automated proposal generation
- Fraud detection in listings
- Skill gap analysis
- Earning predictions

### Phase 3 (Admin Dashboard)
- User management
- Job visibility controls
- Feature flags
- Analytics dashboard
- Referral bonus management
- Content moderation

### Phase 4 (Advanced Features)
- In-app messaging
- Video interviews
- Skill assessments
- Blockchain integration
- Real-time notifications
- Advanced analytics

## 📝 License

Proprietary - All rights reserved

## 👨‍💻 Development Team

Built with ❤️ by the GigPro team

## 📞 Support

For support, email support@gigpro.com or visit our help center.

---

**Version:** 1.0.0  
**Last Updated:** 2025  
**Status:** MVP Complete ✅
