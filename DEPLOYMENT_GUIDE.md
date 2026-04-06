# GigPro Deployment Guide

## Prerequisites

### 1. Required Accounts
- [ ] Apple Developer Account ($99/year) - https://developer.apple.com
- [ ] Google Play Console Account ($25 one-time) - https://play.google.com/console
- [ ] Expo Account (Free) - https://expo.dev
- [ ] MongoDB Atlas Account (Free tier available) - https://www.mongodb.com/cloud/atlas
- [ ] Hosting Provider Account (Railway, Heroku, DigitalOcean, AWS, etc.)

### 2. Required Tools
```bash
# Install EAS CLI
npm install -g eas-cli

# Login to Expo
eas login
```

---

## Phase 1: Backend Deployment

### Option A: Deploy to Railway (Recommended for beginners)

1. **Create Railway Account**: https://railway.app

2. **Create New Project**:
   - Click "New Project"
   - Select "Deploy from GitHub repo" or "Empty Project"

3. **Add MongoDB**:
   - In your Railway project, click "+ New"
   - Select "Database" → "Add MongoDB"
   - Copy the `MONGO_URL` connection string

4. **Add FastAPI Service**:
   - Click "+ New" → "GitHub Repo"
   - Select your repository
   - Set root directory to `/backend`

5. **Configure Environment Variables**:
   ```
   MONGO_URL=<your-mongodb-connection-string>
   DB_NAME=gigpro_production
   SECRET_KEY=<generate-strong-random-key>
   ENVIRONMENT=production
   ALLOWED_ORIGINS=https://your-app-domain.com
   ```

6. **Configure Start Command**:
   ```bash
   uvicorn server:app --host 0.0.0.0 --port $PORT
   ```

7. **Deploy**: Railway will auto-deploy on push

8. **Get Your Backend URL**: Copy the provided domain (e.g., `https://your-app.up.railway.app`)

### Option B: Deploy to Heroku

1. Install Heroku CLI:
   ```bash
   brew install heroku/brew/heroku  # Mac
   # or download from heroku.com
   ```

2. Login and create app:
   ```bash
   heroku login
   heroku create gigpro-api
   ```

3. Add MongoDB Atlas:
   - Create free cluster at https://www.mongodb.com/cloud/atlas
   - Get connection string

4. Set environment variables:
   ```bash
   heroku config:set MONGO_URL="your-connection-string"
   heroku config:set SECRET_KEY="your-secret-key"
   heroku config:set ENVIRONMENT="production"
   ```

5. Create Procfile in `/backend`:
   ```
   web: uvicorn server:app --host 0.0.0.0 --port $PORT
   ```

6. Deploy:
   ```bash
   git subtree push --prefix backend heroku main
   ```

---

## Phase 2: Mobile App Configuration

### 1. Update Environment Variables

Edit `/app/frontend/.env`:
```
EXPO_PUBLIC_BACKEND_URL=https://your-production-backend.com
```

### 2. Configure EAS Project

```bash
cd /app/frontend
eas init
```

This creates a project and adds `projectId` to `app.json`.

### 3. Update app.json

Replace placeholders:
- `com.gigpro.app` → Your actual bundle ID
- `YOUR_EAS_PROJECT_ID` → ID from `eas init`

---

## Phase 3: Build Mobile Apps

### iOS Build

1. **First-time setup**:
   ```bash
   eas build:configure
   ```

2. **Create iOS build**:
   ```bash
   eas build --platform ios --profile production
   ```

3. **Wait for build** (15-30 minutes)

4. **Download IPA file** or submit directly to App Store

### Android Build

1. **Create Android build**:
   ```bash
   eas build --platform android --profile production
   ```

2. **Wait for build** (10-20 minutes)

3. **Download AAB file**

---

## Phase 4: App Store Submission

### iOS (Apple App Store)

1. **Prepare Assets**:
   - App Icon: 1024x1024px (no transparency)
   - Screenshots: iPhone 6.7" and iPad 12.9"
   - App Preview Video (optional)

2. **Create App in App Store Connect**:
   - Go to https://appstoreconnect.apple.com
   - Click "+" → "New App"
   - Fill in app information

3. **Upload Build via EAS**:
   ```bash
   eas submit --platform ios
   ```
   
   Or manually upload the IPA via Transporter app

4. **Fill Required Information**:
   - App Privacy: https://www.termsfeed.com/privacy-policy-generator/
   - Support URL: Your website
   - Description, keywords, etc.

5. **Submit for Review**

### Android (Google Play)

1. **Create App in Play Console**:
   - Go to https://play.google.com/console
   - Click "Create app"
   - Fill in basic details

2. **Upload AAB**:
   ```bash
   eas submit --platform android
   ```
   
   Or upload manually via Play Console

3. **Fill Store Listing**:
   - Short description (80 chars)
   - Full description (4000 chars)
   - App icon: 512x512px
   - Feature graphic: 1024x500px
   - Screenshots: At least 2

4. **Content Rating**:
   - Complete IARC questionnaire

5. **Pricing & Distribution**:
   - Select countries
   - Set pricing (Free or Paid)

6. **Submit for Review**

---

## Phase 5: Post-Launch

### Monitoring

1. **Backend Monitoring**:
   - Set up error tracking: Sentry
   - Monitor server logs
   - Check API response times

2. **Mobile Analytics**:
   - Google Analytics for Firebase
   - Crashlytics for crash reports

### Updates

1. **Code changes**:
   ```bash
   # Increment version in app.json
   # Build new version
   eas build --platform all --profile production
   
   # Submit update
   eas submit --platform all
   ```

2. **Backend updates**:
   - Push to main branch (auto-deploys on Railway)
   - Or `git push heroku main` for Heroku

---

## Troubleshooting

### Build Fails

**iOS**:
- Check bundle identifier is unique
- Ensure Apple Developer account is active
- Run `eas build:configure` again

**Android**:
- Ensure package name is unique
- Check all required permissions

### Backend Issues

**500 Errors**:
- Check logs: `heroku logs --tail`
- Verify all environment variables set
- Check MongoDB connection string

**CORS Errors**:
- Add your mobile app domain to `ALLOWED_ORIGINS`
- Ensure CORS middleware is configured

### App Rejection

**iOS Common Issues**:
- Missing privacy policy
- Incomplete App Privacy section
- Missing app permissions descriptions
- Crashes during review

**Android Common Issues**:
- Missing privacy policy URL
- Incomplete content rating
- Dangerous permissions not justified

---

## Cost Breakdown

### One-Time
- Apple Developer: $99/year
- Google Play: $25 one-time

### Monthly (Minimum)
- Railway/Heroku: $5-25/month
- MongoDB Atlas: Free (M0) or $57/month (M10)

### Total First Year
- Minimum: ~$200
- Recommended: ~$1,000

---

## Support

For issues:
1. Check Expo docs: https://docs.expo.dev
2. Railway docs: https://docs.railway.app
3. MongoDB docs: https://www.mongodb.com/docs

---

## Next Steps After Launch

1. Monitor user feedback
2. Track analytics
3. Plan feature updates
4. Respond to reviews
5. Build community

Good luck with your launch! 🚀