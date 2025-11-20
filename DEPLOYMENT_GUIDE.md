# 🚀 Production Deployment Guide

Complete guide to deploying the Ausbildung.de Scraper to free hosting services.

---

## 📋 Pre-Deployment Checklist

### ✅ Required Files Created
- [x] `config.py` - Production configuration
- [x] `wsgi.py` - WSGI entry point
- [x] `Procfile` - Process configuration
- [x] `runtime.txt` - Python version
- [x] `requirements.txt` - Dependencies (with gunicorn)
- [x] `.env.example` - Environment variables template
- [x] `.gitignore` - Ignore sensitive files
- [x] `test_production.py` - Production tests

### ✅ Run Tests
```bash
# Test without server
python test_production.py --no-server

# Test with server (in separate terminal, start: python app.py)
python test_production.py
```

---

## 🌐 Free Hosting Options

### Option 1: Render.com (Recommended) ⭐

**Pros:**
- ✅ Free tier with 750 hours/month
- ✅ PostgreSQL database (free 90 days)
- ✅ Easy deployment from GitHub
- ✅ Automatic HTTPS
- ✅ Good performance

**Cons:**
- ❌ Sleeps after 15 min inactivity
- ❌ Limited to 512MB RAM

**Best For:** Full-featured deployment with database

---

### Option 2: Railway.app

**Pros:**
- ✅ $5 free credit/month
- ✅ Easy GitHub integration
- ✅ Good performance
- ✅ Persistent storage

**Cons:**
- ❌ Credit-based (not unlimited)
- ❌ May need payment method

**Best For:** Production-like environment

---

### Option 3: PythonAnywhere

**Pros:**
- ✅ Forever free tier
- ✅ No credit card required
- ✅ Easy Python setup
- ✅ No sleep/downtime

**Cons:**
- ❌ Limited outbound connections (scraping restricted)
- ❌ Manual deployment
- ❌ Slower performance

**Best For:** Database/search only (not scraping)

---

### Option 4: Fly.io

**Pros:**
- ✅ Free allowance
- ✅ Global deployment
- ✅ Good performance

**Cons:**
- ❌ More complex setup
- ❌ Requires CLI tool

**Best For:** Advanced users

---

## 🎯 Recommended: Deploy to Render.com

### Step 1: Prepare Git Repository

```bash
cd C:\Users\MSI\Desktop\ausbildung.de

# Initialize git (if not done)
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit - Production ready"
```

### Step 2: Create GitHub Repository

1. Go to https://github.com/new
2. Create new repository: `ausbildung-scraper`
3. **Don't** initialize with README
4. Copy the repository URL

### Step 3: Push to GitHub

```bash
# Add remote
git remote add origin https://github.com/YOUR_USERNAME/ausbildung-scraper.git

# Push
git branch -M main
git push -u origin main
```

### Step 4: Deploy on Render.com

1. **Sign Up**: Go to https://render.com
2. **New Web Service**: Click "New +" → "Web Service"
3. **Connect GitHub**: Authorize Render to access your repo
4. **Select Repository**: Choose `ausbildung-scraper`
5. **Configure:**
   ```
   Name: ausbildung-scraper
   Region: Choose closest to you
   Branch: main
   Runtime: Python 3
   Build Command: pip install -r requirements.txt
   Start Command: gunicorn wsgi:app
   ```

6. **Environment Variables:**
   ```
   SECRET_KEY = your-random-secret-key-here
   FLASK_ENV = production
   DATABASE_PATH = /opt/render/project/src/nursing_jobs.db
   ```

7. **Create Web Service** (Free plan)

8. Wait for deployment (~5 minutes)

9. Access at: `https://ausbildung-scraper.onrender.com`

---

## 🔒 Security Configuration

### Generate Secret Key

```python
import secrets
print(secrets.token_hex(32))
```

Use output for `SECRET_KEY` environment variable.

### Environment Variables for Render

Add these in Render dashboard:

```
SECRET_KEY=<your-generated-secret>
FLASK_ENV=production
DEBUG=False
DATABASE_PATH=/opt/render/project/src/nursing_jobs.db
SCRAPER_DELAY=2.0
MAX_JOBS_PER_KEYWORD=20
LOG_LEVEL=INFO
```

---

## 📊 Database Configuration

### SQLite (Default)

```
DATABASE_PATH=/opt/render/project/src/nursing_jobs.db
```

**Note**: Render free tier may lose data on restart. For persistence, use PostgreSQL.

### Upgrade to PostgreSQL (Optional)

1. Add PostgreSQL database in Render
2. Install adapter: Add `psycopg2-binary` to requirements.txt
3. Update `database.py` to support PostgreSQL
4. Set `DATABASE_URL` environment variable

---

## 🧪 Post-Deployment Testing

### 1. Test Homepage

```bash
curl https://your-app.onrender.com/
```

### 2. Test API

```bash
curl https://your-app.onrender.com/api/stats
```

### 3. Test Database Page

Open: `https://your-app.onrender.com/database`

### 4. Test Scraping

1. Go to homepage
2. Set max jobs to 5
3. Start scraping
4. Monitor progress

---

## 🚨 Common Issues & Solutions

### Issue 1: App Won't Start

**Error**: `Application Error`

**Solutions:**
- Check logs in Render dashboard
- Verify `Procfile` is correct
- Check `requirements.txt` has all dependencies
- Verify Python version in `runtime.txt`

### Issue 2: Database Not Persisting

**Problem**: Data lost on restart

**Solution**: Use persistent disk (paid) or PostgreSQL

### Issue 3: Scraping Times Out

**Problem**: Scraping takes too long

**Solution**:
- Reduce `MAX_JOBS_PER_KEYWORD`
- Increase `SCRAPER_DELAY` to 2-3 seconds
- Use background workers (paid tier)

### Issue 4: Import Fails

**Problem**: Can't import JSON files

**Solution**:
- Upload files via SFTP/Git
- Or scrape directly in production

### Issue 5: CORS Errors

**Problem**: Frontend can't access API

**Solution**:
- Check `CORS_ORIGINS` environment variable
- Set to your domain or `*` for testing

---

## 📈 Monitoring & Maintenance

### View Logs (Render)

1. Go to Render dashboard
2. Select your service
3. Click "Logs" tab
4. Real-time log stream

### Monitor Performance

- **CPU/Memory**: Check Render metrics
- **Response Time**: Use built-in analytics
- **Errors**: Monitor logs for exceptions

### Regular Maintenance

**Weekly:**
- Check logs for errors
- Test scraping functionality
- Verify database size

**Monthly:**
- Update dependencies
- Review security headers
- Backup database (if using SQLite)

---

## 🔄 Continuous Deployment

### Automatic Updates

Every `git push` to main branch triggers redeployment:

```bash
# Make changes
git add .
git commit -m "Update feature"
git push

# Render automatically redeploys
```

### Manual Deployment

In Render dashboard:
1. Go to your service
2. Click "Manual Deploy"
3. Select branch
4. Deploy

---

## 💰 Cost Optimization

### Free Tier Limits

**Render Free:**
- 750 hours/month
- 512MB RAM
- Sleeps after 15 min inactivity

**Tips:**
- Use cron-job.org to ping every 14 minutes (prevents sleep)
- Optimize queries to use less RAM
- Use pagination for large datasets

### Upgrade Path

**If you need:**
- No sleep: Upgrade to $7/month plan
- More RAM: $25/month for 2GB
- Persistent DB: Add PostgreSQL $7/month

---

## 🌍 Alternative: PythonAnywhere (Database Only)

**Use Case**: Host database/search interface (scraping won't work due to restrictions)

### Steps:

1. **Sign Up**: https://www.pythonanywhere.com
2. **Upload Code**: Use Git or manual upload
3. **Setup Virtual Environment**:
   ```bash
   mkvirtualenv --python=/usr/bin/python3.10 myenv
   pip install -r requirements.txt
   ```

4. **Configure Web App**:
   - Source code: `/home/yourusername/ausbildung.de`
   - WSGI: Point to `wsgi.py`

5. **Set Environment Variables**: In WSGI file

6. **Reload**: Click reload button

**Access**: `https://yourusername.pythonanywhere.com`

---

## 🔐 Production Security Checklist

Before going live:

- [ ] Change `SECRET_KEY` from default
- [ ] Set `DEBUG=False`
- [ ] Use HTTPS (automatic on Render/Railway)
- [ ] Set proper `CORS_ORIGINS`
- [ ] Review `.gitignore` (no secrets in repo)
- [ ] Enable logging
- [ ] Set rate limiting if needed
- [ ] Review error messages (don't expose internals)
- [ ] Test with production data
- [ ] Have backup plan

---

## 📞 Support & Resources

### Render.com
- Docs: https://render.com/docs
- Community: https://community.render.com
- Support: support@render.com

### Railway.app
- Docs: https://docs.railway.app
- Discord: https://discord.gg/railway

### General
- Flask Deployment: https://flask.palletsprojects.com/en/latest/deploying/
- Gunicorn Docs: https://docs.gunicorn.org

---

## 🎉 Success Criteria

Your deployment is successful when:

✅ Homepage loads without errors
✅ Database search works
✅ Can import JSON files
✅ Scraping works (may be slow)
✅ Statistics display correctly
✅ Export emails works
✅ No errors in logs
✅ HTTPS is enabled
✅ Response time < 2 seconds

---

## 📝 Quick Deploy Checklist

```bash
# 1. Run tests
python test_production.py --no-server

# 2. Initialize git
git init
git add .
git commit -m "Production ready"

# 3. Create GitHub repo
# (via website)

# 4. Push to GitHub
git remote add origin <your-repo-url>
git push -u origin main

# 5. Deploy on Render
# (via website - connect GitHub repo)

# 6. Set environment variables
# (in Render dashboard)

# 7. Wait for deployment
# (~5 minutes)

# 8. Test deployment
curl https://your-app.onrender.com/api/stats

# 9. Access your app!
# https://your-app.onrender.com
```

---

**You're ready to deploy! 🚀**

**Recommended Next Steps:**
1. Push code to GitHub
2. Deploy on Render.com
3. Test all features
4. Import some data
5. Share with users!
