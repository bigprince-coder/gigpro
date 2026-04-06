# Railway Deployment Guide for GigPro Backend

## Step-by-Step Deployment Process

### Step 1: Create Railway Account

1. Go to https://railway.app
2. Click "Login" or "Start a New Project"
3. Sign up with **GitHub** (recommended) or email
4. Verify your account

---

### Step 2: Create New Project

1. Click "+ New Project" in Railway dashboard
2. Select "Deploy from GitHub repo"
3. **If asked to connect GitHub**:
   - Click "Configure GitHub App"
   - Select your repository (or all repositories)
   - Click "Install & Authorize"
4. **If you don't have GitHub**:
   - Select "Empty Project" instead
   - We'll upload code manually (Option B below)

---

### Step 3: Add MongoDB Database

1. In your Railway project, click "+ New"
2. Select "Database"
3. Choose "Add MongoDB"
4. Wait for MongoDB to deploy (~1 minute)
5. Click on MongoDB service
6. Go to "Variables" tab
7. **Copy the `MONGO_URL`** (looks like: `mongodb://mongo.railway.internal:27017`)

---

### Step 4: Deploy Backend Service

#### Option A: Deploy from GitHub (Recommended)

1. Push your code to GitHub:
   ```bash
   cd /app
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/yourusername/gigpro.git
   git push -u origin main
   ```

2. In Railway:
   - Click "+ New"
   - Select "GitHub Repo"
   - Choose your repository
   - Set **Root Directory** to `backend`
   - Click "Deploy"

#### Option B: Deploy from Local (If no GitHub)

1. Install Railway CLI:
   ```bash
   npm install -g @railway/cli
   # or
   curl -fsSL https://railway.app/install.sh | sh
   ```

2. Login and deploy:
   ```bash
   cd /app/backend
   railway login
   railway link  # Link to your project
   railway up
   ```

---

### Step 5: Configure Environment Variables

1. Click on your backend service in Railway
2. Go to "Variables" tab
3. Click "+ New Variable"
4. Add these variables one by one:

```
MONGO_URL = <paste MongoDB URL from Step 3>
DB_NAME = gigpro_production
ADZUNA_APP_ID = ba45f309
ADZUNA_APP_KEY = afe552b4d3ec778b9134d096467e9145
SECRET_KEY = <generate strong random key>
ENVIRONMENT = production
ALLOWED_ORIGINS = *
RATE_LIMIT_PER_MINUTE = 60
```

**To generate SECRET_KEY:**
```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

5. Click "Deploy" or wait for auto-deploy

---

### Step 6: Get Your Production URL

1. Go to "Settings" tab in your backend service
2. Scroll to "Domains" section
3. Click "Generate Domain"
4. Copy the generated URL (e.g., `https://gigpro-production.up.railway.app`)
5. **Save this URL** - you'll need it for the mobile app!

---

### Step 7: Test Your Production Backend

```bash
# Replace with your actual Railway URL
BACKEND_URL="https://your-app.up.railway.app"

# Test health check
curl $BACKEND_URL/api/docs

# Test signup
curl -X POST $BACKEND_URL/api/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"test@production.com","password":"test123","full_name":"Test User"}'

# Test jobs endpoint (use token from signup response)
curl -X GET "$BACKEND_URL/api/jobs?search=developer" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

If you see real job listings, **you're live!** 🎉

---

### Step 8: Update Mobile App

1. Update `/app/frontend/.env`:
   ```
   EXPO_PUBLIC_BACKEND_URL=https://your-app.up.railway.app
   ```

2. Restart Expo:
   ```bash
   cd /app/frontend
   yarn start
   ```

3. Test the mobile app with production backend!

---

## Troubleshooting

### Build Fails

**Check logs:**
1. Go to backend service in Railway
2. Click "Deployments" tab
3. Click on latest deployment
4. Check build logs

**Common issues:**
- Missing dependencies in requirements.txt
- Python version mismatch
- MongoDB connection string wrong

**Fix:**
- Ensure `requirements.txt` is up to date
- Set `NIXPACKS_PYTHON_VERSION=3.11` in variables

### App Crashes on Start

**Check runtime logs:**
1. Click "View Logs" in Railway dashboard
2. Look for error messages

**Common issues:**
- Missing environment variables
- MongoDB not accessible
- Wrong SECRET_KEY format

**Fix:**
- Double-check all environment variables
- Ensure MongoDB service is running
- Regenerate SECRET_KEY if needed

### CORS Errors

**Symptom:** Mobile app can't connect

**Fix:**
1. Update `ALLOWED_ORIGINS` in Railway:
   ```
   ALLOWED_ORIGINS=*
   ```
2. For production, set to specific domain:
   ```
   ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
   ```

### Database Connection Fails

**Check:**
1. MongoDB service is running
2. MONGO_URL is correct
3. Services are in same project

**Fix:**
- Use the internal MongoDB URL: `mongodb://mongo.railway.internal:27017`
- Not the external public URL

---

## Costs

### Railway Pricing:

**Hobby Plan (Free Trial)**:
- $5 free credit per month
- ~$5/month for small apps
- Perfect for testing

**Pro Plan**:
- $20/month
- More resources
- Better for production

**Estimated Costs for GigPro:**
- Backend service: $3-5/month
- MongoDB: $2-3/month
- **Total: ~$5-8/month**

---

## Post-Deployment Checklist

- [ ] Backend deployed successfully
- [ ] MongoDB connected
- [ ] All environment variables set
- [ ] Production URL generated
- [ ] Backend tested with curl
- [ ] Mobile app updated with new URL
- [ ] Real jobs loading from Adzuna
- [ ] Signup/login working
- [ ] Wallet working
- [ ] Rewards working

---

## Next Steps After Deployment

1. **Monitor logs** - Check Railway dashboard regularly
2. **Set up alerts** - Get notified if app crashes
3. **Add custom domain** (optional):
   - Buy domain from Namecheap/GoDaddy
   - Point to Railway URL
   - Add SSL certificate (automatic)

4. **Scale if needed**:
   - Increase resources in Railway settings
   - Add Redis for caching
   - Set up backups

---

## Support Resources

- Railway Docs: https://docs.railway.app
- Railway Discord: https://discord.gg/railway
- Railway Status: https://status.railway.app

---

**Good luck with your deployment!** 🚀
