# Web Application for Ausbildung.de Scraper

## 🌟 Overview

A beautiful, modern web dashboard to launch and monitor scraping jobs for nursing positions on ausbildung.de. Track progress in real-time, view statistics, and download results - all from your browser!

## ✨ Features

### 🎛️ Control Panel
- **Start/Stop Scraping**: Launch scraping jobs with a single click
- **Configure Jobs**: Set max jobs per keyword (5-100)
- **Real-time Status**: See exactly what the scraper is doing

### 📊 Live Statistics Dashboard
- **Current Jobs Found**: Jobs discovered in current scrape
- **Emails Found**: Email addresses extracted in current scrape
- **Total Jobs Scraped**: All-time total across all scrapes
- **Unique Emails**: Total unique email addresses collected

### 📈 Real-Time Progress
- **Visual Progress Bar**: See scraping progress at a glance
- **Status Updates**: Know which keyword is being searched
- **Job Counter**: Track jobs processed vs total jobs
- **Live Status Indicator**: Color-coded status (idle/running/error)

### 📁 Results Management
- **View All Results**: See all previous scraping sessions
- **Download Results**: Download JSON files directly
- **Result Details**: View job count, email count, companies
- **Timestamp Tracking**: Know exactly when each scrape was done

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Launch the Web App
```bash
python start_app.py
```

The app will:
- Start the web server
- Automatically open your browser
- Navigate to http://localhost:5000

### Alternative: Manual Start
```bash
python app.py
```
Then open your browser to: http://localhost:5000

## 📱 Using the Web Dashboard

### Starting a Scraping Job

1. **Set Configuration**
   - Enter "Max Jobs Per Keyword" (default: 20)
   - Recommended: 10-30 for quick results, 50-100 for comprehensive data

2. **Click "Start Scraping"**
   - The scraper begins immediately
   - Progress updates in real-time (every second)
   - Statistics update live

3. **Monitor Progress**
   - Watch the progress bar fill up
   - See current keyword being searched
   - View jobs and emails found in real-time

4. **Wait for Completion**
   - Status shows "Completed!" when done
   - Results automatically saved
   - New result appears in results table

### Viewing Results

1. **Results Table**
   - Shows all scraping sessions
   - Displays date, job count, email count
   - Lists unique companies found

2. **View Details**
   - Click "View" to see full data
   - Data displayed in browser console
   - Shows all extracted fields

3. **Download Results**
   - Click "Download" to get JSON file
   - Use for further analysis
   - Import into Excel, Python, etc.

## 🎨 Dashboard Features

### Status Indicators

- **🟢 Green Pulsing**: Scraping in progress
- **⚫ Gray**: Idle, ready to start
- **🔴 Red**: Error occurred

### Progress Bar

- Shows percentage complete
- Updates every second
- Visual representation of scraping progress

### Real-Time Statistics

Updated every second during scraping:
- Current jobs found
- Emails discovered
- Jobs processed vs total

## 🔧 Technical Details

### Architecture

```
Web Browser (Frontend)
    ↕ HTTP/REST API
Flask Server (Backend)
    ↕
Scraper Module (ausbildung_scraper_v2.py)
    ↕
Ausbildung.de Website
```

### API Endpoints

- `GET /` - Main dashboard page
- `POST /api/start` - Start scraping job
- `POST /api/stop` - Stop current job
- `GET /api/status` - Get current progress
- `GET /api/results` - List all result files
- `GET /api/results/<filename>` - Get specific result
- `GET /api/download/<filename>` - Download result file
- `GET /api/stats` - Get overall statistics

### Technology Stack

- **Backend**: Flask (Python web framework)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Styling**: Custom CSS with gradient design
- **Real-time Updates**: Polling (1 second interval)
- **Threading**: Background scraping with Python threads

## 📊 Data Flow

1. User clicks "Start Scraping"
2. Frontend sends POST to /api/start
3. Backend starts scraper in background thread
4. Scraper updates global state as it runs
5. Frontend polls /api/status every second
6. Dashboard updates in real-time
7. On completion, results saved to JSON
8. Results table refreshes automatically

## 🎯 Tips for Best Results

### Performance

- **Small jobs** (10-20 per keyword): ~5-10 minutes
- **Medium jobs** (30-50 per keyword): ~15-30 minutes
- **Large jobs** (80-100 per keyword): ~45-90 minutes

### Recommendations

1. **Start Small**: Test with 10 jobs per keyword first
2. **Monitor Progress**: Watch the real-time updates
3. **Check Results**: Verify data quality before large scrapes
4. **Save Results**: Download important results for backup

### Network

- Keep browser tab open during scraping
- Don't close the terminal/command prompt
- Ensure stable internet connection
- Server runs on localhost:5000

## 🛡️ Safety Features

### Built-in Protections

- **Thread Safety**: Background scraping doesn't block UI
- **Error Handling**: Errors caught and displayed
- **Stop Function**: Can stop scraping anytime
- **Intermediate Saves**: Progress saved every 10 jobs
- **Polite Scraping**: 1-2 second delays between requests

### Data Security

- Files saved locally only
- No external data transmission
- Secure file downloads
- Path traversal protection

## 🐛 Troubleshooting

### Server Won't Start

**Error**: "Address already in use"
- **Solution**: Port 5000 is busy. Change port in app.py:
  ```python
  app.run(debug=False, host='0.0.0.0', port=5001)
  ```

### Can't Access Dashboard

**Error**: Browser shows "Cannot connect"
- **Solution**:
  1. Check if server is running (look for startup message)
  2. Try http://127.0.0.1:5000 instead
  3. Check firewall settings

### Scraping Stops Unexpectedly

**Possible Causes**:
- Internet connection lost
- Website temporarily unavailable
- Server error

**Solution**:
- Check error messages in dashboard
- Restart the scraper
- Try with fewer jobs per keyword

### No Progress Updates

**Issue**: Progress bar not moving
- **Solution**: Refresh the browser page
- Check browser console for errors (F12)

## 📁 File Structure

```
ausbildung.de/
├── app.py                    # Flask server
├── start_app.py             # Launcher script
├── ausbildung_scraper_v2.py # Scraper module
├── templates/
│   └── index.html           # Dashboard UI
└── nursing_jobs_*.json      # Result files
```

## 🔮 Future Enhancements

Possible additions:
- [ ] Email validation and verification
- [ ] Export to Excel/CSV
- [ ] Filter and search results
- [ ] Dark mode
- [ ] User authentication
- [ ] Scheduled automatic scraping
- [ ] Email notifications on completion
- [ ] Database integration
- [ ] Advanced analytics charts

## 📝 Notes

### Browser Compatibility

Tested on:
- ✅ Chrome/Edge (Recommended)
- ✅ Firefox
- ✅ Safari
- ⚠️ Internet Explorer (Not recommended)

### Server Configuration

Default settings:
- **Host**: 0.0.0.0 (accessible from network)
- **Port**: 5000
- **Debug**: False in production
- **Threading**: Enabled

To run on different port:
```python
app.run(debug=False, host='0.0.0.0', port=8080)
```

### Security Considerations

- Server accessible on local network
- No authentication (add if needed)
- File access restricted to current directory
- CORS enabled for API access

## ✅ Checklist for First Use

- [ ] Install Python dependencies
- [ ] Run start_app.py
- [ ] Browser opens automatically
- [ ] Dashboard loads successfully
- [ ] Start a test scrape (10 jobs)
- [ ] Monitor progress in real-time
- [ ] View results when complete
- [ ] Download JSON file
- [ ] Check data quality

## 🎉 Success Criteria

Your web app is working correctly if:
1. Dashboard loads without errors
2. Statistics show correctly
3. Start button launches scraper
4. Progress bar updates in real-time
5. Status messages appear
6. Results table populates after scraping
7. Download button works
8. JSON files saved correctly

---

**Enjoy your web-based scraping dashboard!** 🚀

For issues or questions, check the main README.md or PROJECT_SUMMARY.md files.
