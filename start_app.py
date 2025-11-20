"""
Simple launcher for the Ausbildung.de Scraper Web App
"""

import sys
import webbrowser
import time
from threading import Timer

def open_browser():
    """Open browser after a short delay"""
    webbrowser.open('http://localhost:5000')

if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║     🏥 AUSBILDUNG.DE NURSING JOB SCRAPER - WEB DASHBOARD        ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝

Starting the web application...

📱 Features:
   ✓ Launch scraping jobs from your browser
   ✓ Real-time progress tracking
   ✓ View scraped jobs and emails
   ✓ Download results as JSON
   ✓ Statistics dashboard

🌐 Server will start at: http://localhost:5000

⏳ Opening browser in 2 seconds...

═══════════════════════════════════════════════════════════════════

Press Ctrl+C to stop the server

═══════════════════════════════════════════════════════════════════
""")

    # Open browser after 2 seconds
    Timer(2.0, open_browser).start()

    # Import and run the Flask app
    try:
        from app import app
        app.run(debug=False, host='0.0.0.0', port=5000, threaded=True)
    except KeyboardInterrupt:
        print("\n\n✅ Server stopped. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Error starting server: {e}")
        input("Press Enter to exit...")
        sys.exit(1)
