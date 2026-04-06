# 🚀 Railway Deployment - Quick Start Guide

## ✅ Prerequisites Complete
- Backend code ready
- Adzuna API integrated
- Configuration files created
- Requirements.txt up to date

---

## 📋 Deployment Steps (15-20 minutes)

### **Step 1: Create Railway Account** (2 min)
```
1. Go to: https://railway.app
2. Click "Start a New Project"
3. Sign up with GitHub (recommended)
4. Verify your email
```

### **Step 2: Create Project & Add MongoDB** (3 min)
```
1. Click "+ New Project"
2. Select "Empty Project" (name it "GigPro")
3. Click "+ New" → "Database" → "MongoDB"
4. Wait for MongoDB to deploy
5. Click MongoDB service → "Variables" tab
6. COPY the MONGO_URL (save for later)
```

### **Step 3: Deploy Backend** (5 min)

**Option A - From GitHub** (Recommended):
```bash
# 1. Initialize git
cd /app
git init
git add .
git commit -m "GigPro backend ready for deployment"

# 2. Create GitHub repo and push
git remote add origin https://github.com/YOUR_USERNAME/gigpro.git
git push -u origin main

# 3. In Railway:
- Click "+ New" → "GitHub Repo"
- Select your gigpro repo
- Set Root Directory: backend
- Click "Deploy"
```

**Option B - Railway CLI** (If no GitHub):
```bash
# Install Railway CLI
npm install -g @railway/cli

# Deploy
cd /app/backend
railway login
railway init
railway up
```

### **Step 4: Set Environment Variables** (5 min)
```
In Railway dashboard:
1. Click your backend service
2. Go to "Variables" tab
3. Click "New Variable" and add each:

MONGO_URL = <paste from Step 2>
DB_NAME = gigpro_production
ADZUNA_APP_ID = ba45f309
ADZUNA_APP_KEY = afe552b4d3ec778b9134d096467e9145
SECRET_KEY = <generate below>
ENVIRONMENT = production
ALLOWED_ORIGINS = *
RATE_LIMIT_PER_MINUTE = 60
```

**Generate SECRET_KEY:**
```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

### **Step 5: Get Production URL** (1 min)
```
1. Go to backend service → "Settings" tab
2. Scroll to "Domains"
3. Click "Generate Domain"
4. COPY the URL (e.g., gigpro-production.up.railway.app)
```

### **Step 6: Test Production Backend** (2 min)
```bash
# Replace with your actual URL
URL="https://YOUR-APP.up.railway.app"

# Test
curl $URL/api/docs
```

If you see the API docs, **YOU'RE LIVE!** 🎉

---

## 🎯 After Deployment

### **Update Mobile App:**
```bash
# Edit /app/frontend/.env
EXPO_PUBLIC_BACKEND_URL=https://YOUR-APP.up.railway.app

# Restart
cd /app/frontend
sudo supervisorctl restart expo
```

### **Test Mobile App:**
- Open GigPro on your phone
- Try signing up
- Search for jobs
- Should see real Adzuna jobs!

---

## ⚠️ Common Issues

| Problem | Solution |
|---------|----------|
| Build fails | Check Railway logs, ensure requirements.txt is correct |
| Can't connect to MongoDB | Use internal URL: `mongodb://mongo.railway.internal:27017` |
| CORS errors | Set `ALLOWED_ORIGINS=*` temporarily |
| 500 errors | Check Runtime logs in Railway dashboard |

---

## 💰 Costs

**Hobby Plan** (Recommended for testing):
- $5 free credit/month
- ~$5-8/month for GigPro
- Perfect for MVP

**Upgrade later if needed**

---

## 📞 Need Help?

1. Check `/app/RAILWAY_DEPLOYMENT.md` for full guide
2. Railway Discord: https://discord.gg/railway
3. Railway Docs: https://docs.railway.app

---

## ✅ Success Checklist

- [ ] Railway account created
- [ ] MongoDB added and running
- [ ] Backend deployed successfully
- [ ] Environment variables set
- [ ] Production URL generated
- [ ] Backend tested (curl /api/docs works)
- [ ] Mobile app updated with new URL
- [ ] Real jobs loading from Adzuna

---

**Ready to deploy? Follow the steps above!**

**When you finish, let me know your production URL and I'll help you test it!** 🚀
