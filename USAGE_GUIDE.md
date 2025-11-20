# 🚀 Quick Usage Guide

## Two Ways to Use This Scraper

### 1️⃣ Web Application (Recommended) ⭐

**For**: Visual interface, real-time monitoring, easy management

**How to start**:
```bash
# Option A: Double-click (Windows)
START_WEB_APP.bat

# Option B: Command line
python start_app.py

# Option C: Direct Flask
python app.py
```

**What you get**:
- 🎨 Beautiful dashboard
- 📊 Real-time progress tracking
- 📈 Live statistics
- 📁 Results management
- 💾 Easy downloads

**Best for**:
- First-time users
- Visual monitoring
- Multiple scraping sessions
- Comparing results

---

### 2️⃣ Command Line Script

**For**: Quick scraping, automation, scripting

**How to start**:
```bash
# Option A: Simple runner
python run_scraper.py

# Option B: Direct scraper v2
python ausbildung_scraper_v2.py

# Option C: Test mode (3 jobs only)
python test_scraper.py
```

**What you get**:
- ⚡ Fast execution
- 📝 Console output
- 💾 Automatic JSON save
- 🔄 Progress messages

**Best for**:
- Quick one-off scrapes
- Automated workflows
- Server environments
- Cron jobs

---

## 📊 Analyzing Results

After scraping (either method), analyze your data:

```bash
# Automatic analysis (finds latest file)
python analyze_results.py

# Analyze specific file
python analyze_results.py nursing_jobs_ausbildung_20251120_124607.json
```

**Outputs**:
- 📧 `*_emails.txt` - All unique emails
- 📋 `*_contacts.txt` - Contact information (TSV)
- 📊 Console statistics

---

## 🎯 Recommended Workflow

### For Beginners

1. **Start Web App**: `python start_app.py`
2. **Test First**: Set max jobs to 10
3. **Click "Start Scraping"**
4. **Watch Progress**: See real-time updates
5. **Download Results**: Click download button
6. **Analyze**: Run `python analyze_results.py`

### For Advanced Users

1. **Configure**: Edit `run_scraper.py`
   ```python
   MAX_JOBS_PER_KEYWORD = 50  # Increase for more data
   ```
2. **Run**: `python run_scraper.py`
3. **Analyze**: `python analyze_results.py`
4. **Process**: Use JSON data in your scripts

### For Automation

```bash
# Schedule this command (Windows Task Scheduler / Cron)
python run_scraper.py && python analyze_results.py
```

---

## 📁 Understanding Output Files

### JSON Results
- **Format**: `nursing_jobs_ausbildung_YYYYMMDD_HHMMSS.json`
- **Contains**: All scraped data (20+ fields per job)
- **Use**: Import into Excel, databases, analysis tools

### Email Lists
- **Format**: `*_emails.txt`
- **Contains**: One email per line
- **Use**: Email campaigns, contact lists, CRM import

### Contact Lists
- **Format**: `*_contacts.txt`
- **Contains**: Tab-separated values (Company, Email, Phone, Location, Contact)
- **Use**: Import into Excel, Google Sheets, CRM

---

## ⚙️ Configuration Options

### Web App Configuration

Edit in browser before starting:
- **Max Jobs Per Keyword**: 5-100 (default: 20)

### Script Configuration

Edit `run_scraper.py`:
```python
MAX_JOBS_PER_KEYWORD = 20  # Jobs per keyword
SAVE_INTERMEDIATE = True    # Save every 10 jobs
```

Edit `ausbildung_scraper_v2.py`:
```python
self.nursing_keywords = [
    'Pflegefachmann',  # Add/remove keywords
    'Krankenpfleger',
    # ... more keywords
]
```

---

## 🎓 Example Use Cases

### Case 1: Quick Email Collection
```bash
# 1. Set max jobs to 30 in web app
# 2. Start scraping
# 3. Wait 10-15 minutes
# 4. Download *_emails.txt
# Result: ~20-30 unique email addresses
```

### Case 2: Comprehensive Database
```bash
# 1. Edit run_scraper.py: MAX_JOBS_PER_KEYWORD = 100
# 2. Run: python run_scraper.py
# 3. Wait ~1 hour
# 4. Import JSON into database
# Result: 500-800 job listings with full details
```

### Case 3: Daily Updates
```bash
# Windows Task Scheduler / Cron:
# Schedule: Daily at 2 AM
# Command: python run_scraper.py
# Result: Fresh data every morning
```

---

## 💡 Tips & Tricks

### Speed vs Quality

**Fast** (5-10 jobs/keyword):
- ⏱️ 5-10 minutes
- 📧 ~10-15 emails
- 🎯 Quick results

**Balanced** (20-30 jobs/keyword): ⭐ **Recommended**
- ⏱️ 15-30 minutes
- 📧 ~30-50 emails
- 🎯 Good coverage

**Comprehensive** (80-100 jobs/keyword):
- ⏱️ 1-2 hours
- 📧 ~100-150 emails
- 🎯 Maximum data

### Network Optimization

- Run during off-peak hours (night)
- Use stable internet connection
- Don't interrupt during scraping
- Monitor for errors

### Data Quality

- Start with test run (10 jobs)
- Check sample data quality
- Adjust keywords if needed
- Remove duplicates in post-processing

---

## 🆘 Quick Troubleshooting

### Web App Won't Start
```bash
# Check if port is busy
netstat -ano | findstr :5000

# Use different port
# Edit app.py: app.run(port=5001)
```

### Scraper Finds No Results
- Check internet connection
- Verify ausbildung.de is accessible
- Try different keywords
- Check website hasn't changed structure

### Progress Stuck
- Wait 2-3 minutes (might be slow page)
- Check network connection
- Restart and try with fewer jobs

---

## 📚 Learning Path

### Beginner
1. ✅ Read QUICK_START.md
2. ✅ Run test scraper
3. ✅ Use web app with 10 jobs
4. ✅ Analyze results

### Intermediate
1. ✅ Customize keywords
2. ✅ Increase job count to 30-50
3. ✅ Use command line scripts
4. ✅ Process JSON in Python/Excel

### Advanced
1. ✅ Modify scraper code
2. ✅ Add custom fields
3. ✅ Integrate with database
4. ✅ Build automation workflows

---

## 🎉 Success Checklist

After reading this guide, you should be able to:
- [ ] Start the web app
- [ ] Launch a scraping job
- [ ] Monitor progress in real-time
- [ ] Download and view results
- [ ] Analyze extracted emails
- [ ] Run command line scripts
- [ ] Configure scraping parameters
- [ ] Understand output formats
- [ ] Troubleshoot basic issues
- [ ] Choose the right method for your needs

---

**Happy Scraping!** 🏥📧

Need more help? Check:
- `README.md` - Full documentation
- `WEB_APP_README.md` - Web app details
- `PROJECT_SUMMARY.md` - Technical overview
