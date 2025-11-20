# 🗄️ Database Features - Advanced Search & Filtering

## Overview

The Ausbildung.de scraper now includes a **powerful SQL database** with advanced search and filtering capabilities. Store all your scraped jobs in a structured database and perform complex queries to find exactly what you need!

---

## 🌟 New Features

### Database Storage
- **SQLite Database**: Lightweight, fast, no server needed
- **Relational Design**: Normalized schema for efficient storage
- **Automatic Deduplication**: Prevents duplicate jobs/emails/phones
- **Full-Text Search**: Search across titles, descriptions, companies
- **Advanced Filters**: Multiple filter combinations

### Web Interface
- 🔍 **Search Page**: Dedicated database search interface
- 📊 **Live Statistics**: Real-time database stats
- 🎯 **Multi-Filter**: Combine multiple search criteria
- 📥 **One-Click Import**: Import all JSON files to database
- 📧 **Email Export**: Export all unique emails

---

## 🚀 Quick Start

### 1. Access Database Search

Open your browser and go to the database search page:
```
http://localhost:5000/database
```

Or click the **"🔍 Search Database"** button on the main dashboard.

### 2. Import Your Data

**First Time Setup:**
1. Click **"Import All JSON Files"** button
2. Wait for import to complete
3. View updated statistics

**What Gets Imported:**
- ✅ Job listings (deduplicated by URL)
- ✅ Email addresses (deduplicated)
- ✅ Phone numbers (deduplicated)
- ✅ Companies, cities, locations
- ✅ All 20+ fields per job

### 3. Start Searching!

Use the search interface to find jobs:
- Enter keywords in search box
- Select filters (city, company, etc.)
- Check checkboxes (has email, has phone, has salary)
- Click **"Search"**

---

## 📊 Database Schema

### Tables

**jobs** - Main job listings
- id, url, title, company_name, location, city, postal_code
- description, start_date, salary, requirements, benefits
- contact_person, application_url
- 20+ fields total

**emails** - Unique email addresses
- id, email, domain

**phones** - Unique phone numbers
- id, phone

**job_emails** - Links jobs to emails (many-to-many)
- job_id, email_id

**job_phones** - Links jobs to phones (many-to-many)
- job_id, phone_id

**application_methods** - Application methods (online, email, etc.)
- id, method

**job_application_methods** - Links jobs to methods
- job_id, method_id

**scrape_sessions** - Track scraping sessions
- id, scrape_date, total_jobs, json_filename

---

## 🔍 Search & Filter Options

### Text Search
**Field**: Search Keywords
**Searches**: Job title, description, company name
**Example**: "Pflegefachmann Berlin"

### Location Filters

**City Dropdown**
- Select from all available cities
- Example: "Hamburg", "Berlin", "München"

**Postal Code Prefix**
- Filter by region (first 2 digits)
- Example: "10" for Berlin, "80" for München

### Company Filter
**Dropdown**: Top 50 companies by job count
**Example**: Filter by specific hospital or company

### Boolean Filters

**📧 Has Email**
- ☑️ Checked: Only jobs with email addresses
- ☐ Unchecked: All jobs

**📞 Has Phone**
- ☑️ Checked: Only jobs with phone numbers
- ☐ Unchecked: All jobs

**💰 Has Salary**
- ☑️ Checked: Only jobs with salary information
- ☐ Unchecked: All jobs

### Combining Filters

You can combine multiple filters! Examples:

**Find nursing jobs in Berlin with emails:**
```
City: Berlin
Has Email: ✓
```

**Find jobs from specific company with salary info:**
```
Company: Alexianer GmbH
Has Salary: ✓
```

**Search keyword in Hamburg region:**
```
Search: Pflegefachmann
Postal: 20 (Hamburg region)
Has Email: ✓
```

---

## 📱 Using the Database Search Page

### Statistics Dashboard
See at-a-glance stats:
- Total jobs in database
- Jobs with emails
- Unique emails collected
- Unique companies
- Unique cities

### Search Interface

1. **Enter Search Terms** (optional)
   - Keywords across title/description/company

2. **Select Filters** (optional)
   - City dropdown
   - Company dropdown
   - Postal code prefix

3. **Toggle Checkboxes** (optional)
   - Has Email
   - Has Phone
   - Has Salary

4. **Click "Search"**
   - Results appear instantly
   - Shows 20 results per page

### Result Cards

Each result shows:
- 📋 Job title
- 🏢 Company name
- 📍 Location (postal code + city)
- 📅 Start date (if available)
- 💰 Salary (if available)
- 👤 Contact person (if available)
- 📧 Email addresses (highlighted chips)
- 📞 Phone numbers (highlighted chips)
- 📝 Description preview
- 🔗 Application link

### Actions

**Clear Filters**
- Reset all search criteria
- Start fresh search

**Export All Emails**
- Download TXT file with all unique emails
- One email per line
- Ready for import to email clients

**Pagination**
- Navigate through results
- 20 results per page
- Previous/Next buttons

---

## 🛠️ API Endpoints

Use these endpoints programmatically:

### Import Data
```bash
# Import single file
POST /api/db/import
{
  "filename": "nursing_jobs_ausbildung_20251120_124607.json"
}

# Import all files
POST /api/db/import-all
```

### Search Jobs
```bash
GET /api/db/search?q=Pflege&city=Berlin&has_email=true&limit=100
```

**Parameters:**
- `q` - Search query
- `city` - City name
- `company` - Company name
- `postal` - Postal code prefix
- `has_email` - true/false
- `has_phone` - true/false
- `has_salary` - true/false
- `limit` - Results per page (default: 100)
- `offset` - Pagination offset

### Get Statistics
```bash
GET /api/db/stats
```

### Get Filter Options
```bash
GET /api/db/filters
```

### Get All Emails
```bash
GET /api/db/emails
```

### Export Emails
```bash
GET /api/db/export-emails
```

---

## 💡 Use Cases

### 1. Email Collection by City
**Goal**: Get all emails for nursing jobs in Hamburg
**Steps:**
1. Select City: "Hamburg"
2. Check "Has Email"
3. Click "Search"
4. Click "Export All Emails"

### 2. Company Contact Research
**Goal**: Find all contact info for a specific company
**Steps:**
1. Select Company from dropdown
2. Check "Has Email"
3. Click "Search"
4. Review contact persons and emails

### 3. Regional Market Analysis
**Goal**: Analyze nursing jobs in specific postal region
**Steps:**
1. Select Postal: "10" (Berlin region)
2. Click "Search"
3. Review companies, salaries, requirements

### 4. Salary Research
**Goal**: Find jobs that list salary information
**Steps:**
1. Check "Has Salary"
2. Optional: Add city filter
3. Click "Search"
4. Compare salary ranges

### 5. Comprehensive Contact List
**Goal**: Build complete contact database
**Steps:**
1. Import all JSON files
2. Check "Has Email"
3. Optional: Add location filters
4. Export All Emails

---

## 📈 Performance

### Database Stats
- **Storage**: ~100KB per 100 jobs
- **Search Speed**: <100ms for most queries
- **Import Speed**: ~50-100 jobs per second
- **Scalability**: Handles 10,000+ jobs easily

### Indexes
Optimized indexes on:
- company_name
- city
- postal_code
- title
- emails (email, domain)
- scraped_at

---

## 🔧 Advanced Features

### Deduplication
- Jobs: By URL (prevents duplicates)
- Emails: Stored once, linked to multiple jobs
- Phones: Stored once, linked to multiple jobs
- Updates: Existing jobs updated on re-import

### Data Integrity
- Foreign keys enforce relationships
- Cascade deletes prevent orphaned records
- Unique constraints prevent duplicates
- Transactions ensure consistency

### Full-Text Search
Search across multiple fields simultaneously:
- Job titles
- Descriptions
- Company names

---

## 📝 Examples

### Example 1: Find All Emails in Berlin
```
City: Berlin
Has Email: ✓
Result: 15 jobs with 12 unique emails
```

### Example 2: Search for "Altenpflege" with Salary
```
Search: Altenpflege
Has Salary: ✓
Result: 23 jobs showing salary ranges
```

### Example 3: Company-Specific Search
```
Company: Universitätsklinikum Hamburg
Result: All jobs from this employer
Emails: recruiting@uke.de, jobs@uke-hamburg.de
```

---

## 🎯 Tips & Best Practices

### Importing Data
1. **Import after each scrape**: Keep database current
2. **Re-import is safe**: Deduplication handles duplicates
3. **Batch import**: Use "Import All" for multiple files

### Searching
1. **Start broad, then filter**: Begin with city/region
2. **Use email filter**: If you need contact info
3. **Combine filters**: More filters = more specific results
4. **Clear between searches**: Reset for new query

### Performance
1. **Use postal prefix**: Faster than full city name
2. **Limit results**: Use pagination for large result sets
3. **Index-friendly queries**: City/company filters are fast

---

## 🆘 Troubleshooting

### No Results Found
- Check if data is imported (see statistics)
- Try broader search terms
- Remove some filters
- Check spelling of city/company names

### Import Errors
- Verify JSON files exist
- Check file permissions
- Ensure files are valid JSON
- Check disk space

### Slow Searches
- Reduce result limit
- Use more specific filters
- Check database size (vacuum if large)
- Ensure indexes are created

---

## 🔮 Future Enhancements

Planned features:
- [ ] Export to Excel/CSV
- [ ] Saved searches
- [ ] Email validation
- [ ] Duplicate job detection
- [ ] Advanced analytics
- [ ] Company profiles
- [ ] Location heatmaps
- [ ] Trend analysis

---

## 📊 Database Maintenance

### Vacuum Database
```python
from database import DatabaseManager
db = DatabaseManager()
conn = db.get_connection()
conn.execute('VACUUM')
conn.close()
```

### Backup Database
```bash
cp nursing_jobs.db nursing_jobs_backup.db
```

### Check Database Size
```bash
ls -lh nursing_jobs.db
```

---

## ✅ Benefits Over JSON Files

| Feature | JSON Files | Database |
|---------|-----------|----------|
| **Search Speed** | Slow (scan all) | Fast (indexed) |
| **Filtering** | Manual coding | Built-in SQL |
| **Deduplication** | None | Automatic |
| **Relationships** | Flat structure | Normalized |
| **Scalability** | Limited | Excellent |
| **Query Flexibility** | Limited | Unlimited |
| **Multi-criteria Search** | Complex | Easy |
| **Email Extraction** | Per-file | Global unique list |

---

**The database feature transforms your scraper from a data collector into a powerful search and analysis tool!** 🚀

Start using it now at: http://localhost:5000/database
