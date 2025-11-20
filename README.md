# Ausbildung.de Nursing Job Scraper

A comprehensive web scraper for extracting nursing-related job offers from ausbildung.de with detailed information including emails, company names, and all available fields.

## Features

- 🔍 Searches for nursing positions using multiple keywords
- 📧 Extracts email addresses from job postings
- 🏢 Captures company/provider names and logos
- 📍 Extracts location information (city, postal code, address)
- 📞 Finds phone numbers
- 💼 Collects job details (title, description, requirements, benefits)
- 📅 Extracts start dates and application deadlines
- 💰 Captures salary information when available
- 🔗 Saves application URLs and methods
- 📊 Exports data to structured JSON format

## Nursing Keywords Searched

The scraper automatically searches for jobs using these keywords:
- Pflege (Care)
- Krankenpfleger (Nurse)
- Altenpfleger (Elderly care nurse)
- Pflegefachmann/Pflegefachfrau (Nursing specialist)
- Gesundheits (Health)
- Krankenschwester (Female nurse)
- Pflegeassistent (Nursing assistant)
- Pflegehelfer (Nursing helper)
- Heilerziehungspfleger (Curative education nurse)

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Quick Start (Recommended)

Use the simple runner script with pre-configured settings:
```bash
python run_scraper.py
```

Edit `run_scraper.py` to adjust the configuration:
- `MAX_JOBS_PER_KEYWORD`: How many jobs to scrape per keyword (default: 20)
- `SAVE_INTERMEDIATE`: Save progress every 10 jobs (default: True)

### Version 1 (Original)

Basic scraper with page-by-page scraping:
```bash
python ausbildung_scraper.py
```

### Version 2 (Enhanced - Recommended)

Improved scraper with better data extraction and JSON-LD support:
```bash
python ausbildung_scraper_v2.py
```

Or use it programmatically:
```python
from ausbildung_scraper_v2 import AusbildungScraperV2

scraper = AusbildungScraperV2()
scraper.run(max_jobs_per_keyword=30, save_intermediate=True)
```

### Test Mode

Test with limited scope before running full scrape:
```bash
python test_scraper.py
```

Parameters:
- `max_jobs_per_keyword`: Maximum number of jobs to scrape per nursing keyword (recommended: 10-50)
- `save_intermediate`: Save progress every 10 jobs to avoid data loss

## Output

The scraper generates a JSON file with the following structure:

```json
{
  "scrape_date": "2025-11-20T12:00:00",
  "total_jobs": 150,
  "jobs_with_emails": 45,
  "jobs": [
    {
      "url": "https://www.ausbildung.de/stellen/...",
      "scraped_at": "2025-11-20T12:00:00",
      "title": "Ausbildung Pflegefachmann (m/w/d)",
      "company_name": "Hospital XYZ",
      "company_logo_url": "https://...",
      "location": "10115 Berlin",
      "city": "Berlin",
      "postal_code": "10115",
      "address": "",
      "description": "Job description...",
      "start_date": "01.09.2025",
      "duration": "3 Jahre",
      "vacancy_count": "5",
      "profession": "Pflegefachmann",
      "emails": ["recruiting@hospital.de"],
      "phone_numbers": ["+49 30 12345678"],
      "website": "https://www.hospital.de",
      "contact_person": "Max Mustermann",
      "application_methods": ["online", "email"],
      "application_url": "https://...",
      "application_deadline": "",
      "requirements": "Requirements text...",
      "benefits": "Benefits text...",
      "salary": "1100 EUR",
      "education_level": "Mittlere Reife",
      "contract_type": "Ausbildung"
    }
  ]
}
```

## Extracted Fields

### Basic Information
- `url`: Job posting URL
- `scraped_at`: Timestamp of scraping
- `title`: Job title
- `company_name`: Employer/provider name
- `company_logo_url`: Company logo image URL

### Location Information
- `location`: Full location string
- `city`: City name
- `postal_code`: Postal/ZIP code
- `address`: Street address (when available)

### Job Details
- `description`: Job description
- `start_date`: Starting date
- `duration`: Training duration
- `vacancy_count`: Number of open positions
- `profession`: Profession category

### Contact Information
- `emails`: List of email addresses
- `phone_numbers`: List of phone numbers
- `website`: Company website
- `contact_person`: Contact person name

### Application Information
- `application_methods`: Available application methods (online, email, etc.)
- `application_url`: Direct application link
- `application_deadline`: Application deadline

### Additional Fields
- `requirements`: Job requirements
- `benefits`: Offered benefits
- `salary`: Salary information
- `education_level`: Required education level
- `contract_type`: Type of contract

## Output Files

Files are saved with timestamp in the filename:
- Format: `nursing_jobs_ausbildung_YYYYMMDD_HHMMSS.json`
- Example: `nursing_jobs_ausbildung_20251120_143022.json`

## Rate Limiting

The scraper includes built-in delays to be respectful to the server:
- 2 seconds between keyword searches
- 1.5 seconds between individual job detail scrapes

## Notes

- The scraper extracts all available fields from job postings
- Some fields may be empty if the information is not available on the page
- Email addresses are extracted using regex patterns
- Phone numbers support German formats
- The scraper is configured to be polite with appropriate delays

## Legal Notice

This scraper is for educational and research purposes. Please ensure you comply with:
- ausbildung.de's Terms of Service
- robots.txt directives
- Applicable data protection laws (GDPR, etc.)
- Use the data responsibly and ethically

## Troubleshooting

If you encounter errors:
1. Check your internet connection
2. Verify that ausbildung.de is accessible
3. Ensure all dependencies are installed
4. Try reducing `max_jobs_per_keyword` or `max_pages` if timeouts occur
5. Check if the website structure has changed
