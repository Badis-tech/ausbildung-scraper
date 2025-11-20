"""
Flask Web Application for Ausbildung.de Nursing Job Scraper
Launch scraping jobs and view results in real-time
"""

from flask import Flask, render_template, jsonify, request, send_file
from flask_cors import CORS
import json
import os
import glob
from datetime import datetime
import threading
from ausbildung_scraper_v2 import AusbildungScraperV2
from database import DatabaseManager
import sys

app = Flask(__name__)
CORS(app)

# Initialize database
db = DatabaseManager()

# Global state for scraping progress
scraping_state = {
    'is_running': False,
    'current_job': 0,
    'total_jobs': 0,
    'current_keyword': '',
    'jobs_found': 0,
    'emails_found': 0,
    'start_time': None,
    'status': 'idle',
    'last_update': datetime.now().isoformat(),
    'errors': [],
    'current_file': None
}

class WebScraperProgress(AusbildungScraperV2):
    """Extended scraper with progress reporting"""

    def __init__(self, update_callback=None):
        super().__init__()
        self.update_callback = update_callback

    def update_progress(self, **kwargs):
        """Update progress state"""
        global scraping_state
        scraping_state.update(kwargs)
        scraping_state['last_update'] = datetime.now().isoformat()
        if self.update_callback:
            self.update_callback(scraping_state)

    def search_nursing_jobs(self, keyword, max_results=50):
        """Override with progress reporting"""
        self.update_progress(
            current_keyword=keyword,
            status=f'Searching for: {keyword}'
        )
        return super().search_nursing_jobs(keyword, max_results)

    def scrape_job_details(self, job_url):
        """Override with progress reporting"""
        global scraping_state
        scraping_state['current_job'] += 1
        self.update_progress(
            status=f'Scraping job {scraping_state["current_job"]}/{scraping_state["total_jobs"]}'
        )

        result = super().scrape_job_details(job_url)

        if result:
            scraping_state['jobs_found'] += 1
            if result.get('emails'):
                scraping_state['emails_found'] += len(result['emails'])
            self.update_progress(
                jobs_found=scraping_state['jobs_found'],
                emails_found=scraping_state['emails_found']
            )

        return result

    def run(self, max_jobs_per_keyword=30, save_intermediate=True):
        """Override run with progress tracking"""
        global scraping_state

        try:
            scraping_state.update({
                'is_running': True,
                'current_job': 0,
                'jobs_found': 0,
                'emails_found': 0,
                'start_time': datetime.now().isoformat(),
                'status': 'Starting scraper...',
                'errors': []
            })

            # Search phase
            all_job_urls = set()
            for keyword in self.nursing_keywords:
                self.update_progress(status=f'Searching for: {keyword}')
                job_urls = self.search_nursing_jobs(keyword, max_results=max_jobs_per_keyword)
                all_job_urls.update(job_urls)

            scraping_state['total_jobs'] = len(all_job_urls)
            self.update_progress(
                total_jobs=len(all_job_urls),
                status=f'Found {len(all_job_urls)} jobs. Starting scrape...'
            )

            # Scrape phase
            for i, job_url in enumerate(all_job_urls, 1):
                if not scraping_state['is_running']:
                    self.update_progress(status='Stopped by user')
                    break

                job_data = self.scrape_job_details(job_url)
                if job_data:
                    self.results.append(job_data)

                if save_intermediate and i % 10 == 0:
                    self.save_results(suffix=f'_partial_{i}')

            # Save final results
            filename = self.save_results()
            scraping_state['current_file'] = filename
            self.update_progress(
                status='Completed!',
                is_running=False,
                current_file=filename
            )

            return self.results

        except Exception as e:
            scraping_state['errors'].append(str(e))
            scraping_state['status'] = f'Error: {str(e)}'
            scraping_state['is_running'] = False
            raise


# Routes
@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/database')
def database_page():
    """Database search page"""
    return render_template('database.html')

@app.route('/api/start', methods=['POST'])
def start_scraping():
    """Start a new scraping job"""
    global scraping_state

    if scraping_state['is_running']:
        return jsonify({'error': 'Scraping already in progress'}), 400

    # Get configuration from request
    config = request.json or {}
    max_jobs_per_keyword = config.get('max_jobs_per_keyword', 20)

    # Reset state
    scraping_state.update({
        'is_running': True,
        'current_job': 0,
        'total_jobs': 0,
        'current_keyword': '',
        'jobs_found': 0,
        'emails_found': 0,
        'start_time': datetime.now().isoformat(),
        'status': 'Initializing...',
        'errors': [],
        'current_file': None
    })

    # Run scraper in background thread
    def run_scraper():
        try:
            scraper = WebScraperProgress()
            scraper.run(max_jobs_per_keyword=max_jobs_per_keyword, save_intermediate=True)
        except Exception as e:
            scraping_state['errors'].append(str(e))
            scraping_state['is_running'] = False

    thread = threading.Thread(target=run_scraper, daemon=True)
    thread.start()

    return jsonify({'message': 'Scraping started', 'state': scraping_state})

@app.route('/api/stop', methods=['POST'])
def stop_scraping():
    """Stop the current scraping job"""
    global scraping_state
    scraping_state['is_running'] = False
    scraping_state['status'] = 'Stopping...'
    return jsonify({'message': 'Scraping stopped', 'state': scraping_state})

@app.route('/api/status')
def get_status():
    """Get current scraping status"""
    return jsonify(scraping_state)

@app.route('/api/results')
def get_results():
    """Get list of all result files"""
    json_files = glob.glob("nursing_jobs_ausbildung_*.json")
    results = []

    for file in sorted(json_files, reverse=True):
        try:
            with open(file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                results.append({
                    'filename': file,
                    'scrape_date': data.get('scrape_date', ''),
                    'total_jobs': data.get('total_jobs', 0),
                    'jobs_with_emails': data.get('jobs_with_emails', 0),
                    'unique_companies': data.get('unique_companies', 0),
                    'file_size': os.path.getsize(file)
                })
        except:
            pass

    return jsonify(results)

@app.route('/api/results/<filename>')
def get_result_detail(filename):
    """Get detailed result from a specific file"""
    try:
        # Security: only allow files in current directory
        if '..' in filename or '/' in filename or '\\' in filename:
            return jsonify({'error': 'Invalid filename'}), 400

        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return jsonify(data)
    except FileNotFoundError:
        return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download/<filename>')
def download_file(filename):
    """Download a result file"""
    try:
        # Security: only allow files in current directory
        if '..' in filename or '/' in filename or '\\' in filename:
            return jsonify({'error': 'Invalid filename'}), 400

        if not os.path.exists(filename):
            return jsonify({'error': 'File not found'}), 404

        return send_file(filename, as_attachment=True)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats')
def get_stats():
    """Get overall statistics from all scraping results"""
    json_files = glob.glob("nursing_jobs_ausbildung_*.json")

    stats = {
        'total_files': len(json_files),
        'total_jobs_scraped': 0,
        'total_emails_found': 0,
        'unique_companies': set(),
        'unique_emails': set(),
        'cities': set(),
        'latest_scrape': None
    }

    for file in json_files:
        try:
            with open(file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                stats['total_jobs_scraped'] += data.get('total_jobs', 0)

                for job in data.get('jobs', []):
                    if job.get('company_name'):
                        stats['unique_companies'].add(job['company_name'])
                    if job.get('emails'):
                        stats['unique_emails'].update(job['emails'])
                    if job.get('city') and job['city'] not in ['Stadt lädt', '']:
                        stats['cities'].add(job['city'])

                scrape_date = data.get('scrape_date')
                if scrape_date:
                    if not stats['latest_scrape'] or scrape_date > stats['latest_scrape']:
                        stats['latest_scrape'] = scrape_date
        except:
            pass

    # Convert sets to counts
    stats['unique_companies'] = len(stats['unique_companies'])
    stats['unique_emails'] = len(stats['unique_emails'])
    stats['unique_cities'] = len(stats['cities'])
    del stats['cities']

    return jsonify(stats)


# ============================================================================
# DATABASE ENDPOINTS
# ============================================================================

@app.route('/api/db/import', methods=['POST'])
def import_to_database():
    """Import JSON file into database"""
    data = request.json
    filename = data.get('filename')

    if not filename:
        return jsonify({'error': 'Filename required'}), 400

    # Security check
    if '..' in filename or '/' in filename or '\\' in filename:
        return jsonify({'error': 'Invalid filename'}), 400

    if not os.path.exists(filename):
        return jsonify({'error': 'File not found'}), 404

    try:
        stats = db.import_json_file(filename)
        return jsonify({'success': True, 'stats': stats})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/db/import-all', methods=['POST'])
def import_all_to_database():
    """Import all JSON files into database"""
    json_files = glob.glob("nursing_jobs_ausbildung_*.json")

    if not json_files:
        return jsonify({'error': 'No JSON files found'}), 404

    total_stats = {
        'imported': 0,
        'updated': 0,
        'skipped': 0,
        'errors': 0,
        'files_processed': 0
    }

    for file in json_files:
        try:
            stats = db.import_json_file(file)
            total_stats['imported'] += stats.get('imported', 0)
            total_stats['updated'] += stats.get('updated', 0)
            total_stats['skipped'] += stats.get('skipped', 0)
            total_stats['errors'] += stats.get('errors', 0)
            total_stats['files_processed'] += 1
        except Exception as e:
            print(f"Error importing {file}: {e}")
            total_stats['errors'] += 1

    return jsonify({'success': True, 'stats': total_stats})


@app.route('/api/db/search')
def search_database():
    """Search jobs in database with filters"""
    # Get query parameters
    query = request.args.get('q', '')
    city = request.args.get('city', '')
    company = request.args.get('company', '')
    postal_code = request.args.get('postal', '')
    has_email = request.args.get('has_email')
    has_phone = request.args.get('has_phone')
    has_salary = request.args.get('has_salary')
    limit = int(request.args.get('limit', 100))
    offset = int(request.args.get('offset', 0))

    # Convert boolean strings
    has_email = None if has_email is None else has_email.lower() == 'true'
    has_phone = None if has_phone is None else has_phone.lower() == 'true'
    has_salary = None if has_salary is None else has_salary.lower() == 'true'

    try:
        jobs = db.search_jobs(
            query=query if query else None,
            city=city if city else None,
            company=company if company else None,
            postal_code=postal_code if postal_code else None,
            has_email=has_email,
            has_phone=has_phone,
            has_salary=has_salary,
            limit=limit,
            offset=offset
        )
        return jsonify({
            'success': True,
            'count': len(jobs),
            'jobs': jobs
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/db/stats')
def get_database_stats():
    """Get database statistics"""
    try:
        stats = db.get_statistics()
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/db/filters')
def get_filter_options():
    """Get available filter options"""
    try:
        options = db.get_filter_options()
        return jsonify(options)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/db/emails')
def get_all_emails():
    """Get all unique emails from database"""
    try:
        emails = db.get_all_emails()
        return jsonify({'emails': emails, 'count': len(emails)})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/db/export-emails', methods=['GET'])
def export_emails_txt():
    """Export all emails to a text file"""
    try:
        emails = db.get_all_emails()
        filename = f'db_emails_{datetime.now().strftime("%Y%m%d_%H%M%S")}.txt'

        with open(filename, 'w', encoding='utf-8') as f:
            for email in emails:
                f.write(email + '\n')

        return send_file(filename, as_attachment=True, download_name=filename)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    print("=" * 80)
    print("🚀 AUSBILDUNG.DE SCRAPER WEB APP")
    print("=" * 80)
    print("\n📱 Starting web server...")
    print("🌐 Open your browser and go to: http://localhost:5000")
    print("\n⚙️  Server Settings:")
    print("   - Host: localhost")
    print("   - Port: 5000")
    print("   - Debug: True")
    print("\n" + "=" * 80)
    print("Press Ctrl+C to stop the server")
    print("=" * 80 + "\n")

    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)
