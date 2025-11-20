# Quick Start Guide

## 🚀 Get Started in 3 Steps

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Scraper
```bash
python run_scraper.py
```

### 3. Check Results
Your data will be saved in a JSON file named:
```
nursing_jobs_ausbildung_YYYYMMDD_HHMMSS.json
```

## ⚙️ Configuration

Edit `run_scraper.py` to customize:

```python
MAX_JOBS_PER_KEYWORD = 20  # Change this number (10-100)
SAVE_INTERMEDIATE = True    # Save progress every 10 jobs
```

## 📊 What You'll Get

Each job listing includes:
- ✅ Company name and logo
- ✅ Job title and description
- ✅ **Email addresses** (when available)
- ✅ **Phone numbers** (when available)
- ✅ Location (city, postal code)
- ✅ Start date
- ✅ Salary information
- ✅ Application URL
- ✅ Contact person
- ✅ And more!

## 🔍 Nursing Keywords Searched

The scraper automatically searches for:
- Pflegefachmann/Pflegefachfrau
- Krankenpfleger
- Altenpfleger
- Gesundheits (Health-related)
- Pflegeassistent
- Pflegehelfer
- And more...

## 📧 Finding Emails

The scraper automatically extracts:
- ✅ Email addresses from job descriptions
- ✅ Contact emails from application sections
- ✅ Company contact information
- ✅ Recruiter emails

## ⏱️ How Long Does It Take?

- **Test mode** (3 jobs): ~30 seconds
- **Small scrape** (50 jobs): ~5 minutes
- **Medium scrape** (200 jobs): ~20 minutes
- **Large scrape** (500+ jobs): ~1 hour

*Times include polite delays to respect the server*

## 🛡️ Best Practices

1. **Start small**: Test with 10-20 jobs per keyword first
2. **Use intermediate saves**: Keep `SAVE_INTERMEDIATE = True`
3. **Be patient**: The scraper includes delays to be respectful
4. **Check results**: Review the JSON file after completion

## 🔧 Troubleshooting

**Problem**: Script stops or times out
- **Solution**: Reduce `MAX_JOBS_PER_KEYWORD` to 10-15

**Problem**: Few emails found
- **Solution**: This is normal - not all listings include emails. The scraper extracts all available contact information.

**Problem**: Encoding errors on Windows
- **Solution**: Already fixed! The script automatically handles UTF-8 encoding.

## 📁 Output File Structure

```json
{
  "scrape_date": "2025-11-20T12:00:00",
  "total_jobs": 150,
  "jobs_with_emails": 45,
  "jobs": [
    {
      "company_name": "Hospital Name",
      "title": "Pflegefachmann (m/w/d)",
      "emails": ["jobs@hospital.de"],
      "phone_numbers": ["+49 30 12345"],
      "location": "10115 Berlin",
      "salary": "1200 EUR",
      ...
    }
  ]
}
```

## 🎯 Tips for Maximum Results

1. **Customize keywords**: Edit `scraper.nursing_keywords` in the script
2. **Increase limits**: Set `MAX_JOBS_PER_KEYWORD` to 50-100 for comprehensive data
3. **Run during off-hours**: Nighttime scraping may be faster
4. **Process results**: Use the JSON data in Excel, Python pandas, or your database

## ❓ Questions?

Check the full `README.md` for detailed documentation.

---
**Happy Scraping! 🏥📧**
