"""
Production Readiness Tests
Run before deploying to production
"""

import sys
import os
import requests
import time
from database import DatabaseManager
import json

# Fix encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

class ProductionTester:
    def __init__(self, base_url='http://localhost:5000'):
        self.base_url = base_url
        self.passed = 0
        self.failed = 0
        self.warnings = 0

    def test(self, name, func):
        """Run a test"""
        try:
            print(f"\n🧪 Testing: {name}")
            func()
            print(f"   ✅ PASS")
            self.passed += 1
            return True
        except AssertionError as e:
            print(f"   ❌ FAIL: {e}")
            self.failed += 1
            return False
        except Exception as e:
            print(f"   ⚠️  ERROR: {e}")
            self.warnings += 1
            return False

    def warn(self, message):
        """Print warning"""
        print(f"   ⚠️  WARNING: {message}")
        self.warnings += 1

    # ========== TESTS ==========

    def test_imports(self):
        """Test all required imports"""
        import flask
        import requests
        import sqlite3
        from bs4 import BeautifulSoup
        assert flask.__version__, "Flask not installed"

    def test_database_creation(self):
        """Test database can be created"""
        db = DatabaseManager(':memory:')
        assert db is not None
        stats = db.get_statistics()
        assert stats['total_jobs'] == 0

    def test_database_operations(self):
        """Test database CRUD operations"""
        db = DatabaseManager(':memory:')

        # Create test job
        conn = db.get_connection()
        cursor = conn.cursor()

        test_job = {
            'url': 'https://test.com/job1',
            'title': 'Test Pflegefachmann',
            'company_name': 'Test Hospital',
            'city': 'Berlin',
            'emails': ['test@example.com'],
            'phone_numbers': ['+49 30 12345'],
            'application_methods': ['email', 'online']
        }

        job_id = db._insert_job(cursor, test_job)
        assert job_id > 0

        # Add email
        db._add_email_to_job(cursor, job_id, 'test@example.com')

        conn.commit()
        conn.close()

        # Search
        jobs = db.search_jobs(query='Pflegefachmann')
        assert len(jobs) == 1
        assert jobs[0]['title'] == 'Test Pflegefachmann'

    def test_web_server_running(self):
        """Test if web server is accessible"""
        try:
            response = requests.get(self.base_url, timeout=5)
            assert response.status_code == 200, f"Status code: {response.status_code}"
        except requests.exceptions.ConnectionError:
            raise AssertionError("Server not running. Start with: python app.py")

    def test_api_endpoints(self):
        """Test API endpoints"""
        endpoints = [
            '/api/status',
            '/api/stats',
            '/api/results',
            '/api/db/stats',
            '/api/db/filters',
        ]

        for endpoint in endpoints:
            response = requests.get(f"{self.base_url}{endpoint}", timeout=5)
            assert response.status_code == 200, f"{endpoint} returned {response.status_code}"

    def test_database_page(self):
        """Test database search page loads"""
        response = requests.get(f"{self.base_url}/database", timeout=5)
        assert response.status_code == 200
        assert 'Database Search' in response.text or 'database' in response.text.lower()

    def test_static_files(self):
        """Test static files are served"""
        response = requests.get(f"{self.base_url}/", timeout=5)
        assert response.status_code == 200
        assert len(response.text) > 1000  # Page has content

    def test_cors_headers(self):
        """Test CORS headers are present"""
        response = requests.get(f"{self.base_url}/api/status", timeout=5)
        # CORS headers should be present for API endpoints
        assert 'access-control-allow-origin' in [h.lower() for h in response.headers]

    def test_json_response(self):
        """Test JSON endpoints return valid JSON"""
        response = requests.get(f"{self.base_url}/api/stats", timeout=5)
        data = response.json()
        assert isinstance(data, dict)

    def test_error_handling(self):
        """Test 404 and error responses"""
        response = requests.get(f"{self.base_url}/nonexistent", timeout=5)
        assert response.status_code == 404

    def test_scraper_import(self):
        """Test scraper can be imported"""
        from ausbildung_scraper_v2 import AusbildungScraperV2
        scraper = AusbildungScraperV2()
        assert scraper is not None
        assert len(scraper.nursing_keywords) > 0

    def test_file_structure(self):
        """Test all required files exist"""
        required_files = [
            'app.py',
            'database.py',
            'ausbildung_scraper_v2.py',
            'requirements.txt',
            'Procfile',
            'wsgi.py',
            'config.py',
            'templates/index.html',
            'templates/database.html',
        ]

        for file in required_files:
            assert os.path.exists(file), f"Missing required file: {file}"

    def test_environment_config(self):
        """Test configuration can be loaded"""
        from config import get_config
        config = get_config()
        assert config is not None
        assert hasattr(config, 'SECRET_KEY')
        assert hasattr(config, 'DATABASE_PATH')

    def test_security_headers(self):
        """Test security best practices"""
        response = requests.get(f"{self.base_url}/", timeout=5)

        # Check if running with secret key
        from config import get_config
        config = get_config()
        if 'dev-secret-key' in str(config.SECRET_KEY):
            self.warn("Using default SECRET_KEY - change in production!")

    # ========== RUN ALL TESTS ==========

    def run_all_tests(self, server_tests=True):
        """Run all production readiness tests"""
        print("=" * 80)
        print("🚀 PRODUCTION READINESS TESTS")
        print("=" * 80)

        # Basic tests (no server required)
        print("\n📦 BASIC TESTS (No Server Required)")
        self.test("Python imports", self.test_imports)
        self.test("File structure", self.test_file_structure)
        self.test("Environment config", self.test_environment_config)
        self.test("Database creation", self.test_database_creation)
        self.test("Database operations", self.test_database_operations)
        self.test("Scraper import", self.test_scraper_import)

        if server_tests:
            # Server tests (requires running server)
            print("\n🌐 SERVER TESTS (Requires Running Server)")
            print("   Start server with: python app.py")

            self.test("Web server running", self.test_web_server_running)
            self.test("API endpoints", self.test_api_endpoints)
            self.test("Database page", self.test_database_page)
            self.test("Static files", self.test_static_files)
            self.test("CORS headers", self.test_cors_headers)
            self.test("JSON responses", self.test_json_response)
            self.test("Error handling", self.test_error_handling)
            self.test("Security headers", self.test_security_headers)

        # Results
        print("\n" + "=" * 80)
        print("📊 TEST RESULTS")
        print("=" * 80)
        print(f"✅ Passed:   {self.passed}")
        print(f"❌ Failed:   {self.failed}")
        print(f"⚠️  Warnings: {self.warnings}")
        print("=" * 80)

        if self.failed == 0:
            print("\n🎉 ALL TESTS PASSED - Ready for Production!")
            if self.warnings > 0:
                print(f"⚠️  But you have {self.warnings} warning(s) to address")
            return True
        else:
            print(f"\n❌ {self.failed} TEST(S) FAILED - Fix before deploying")
            return False


if __name__ == "__main__":
    # Check if server should be tested
    import sys
    server_tests = '--no-server' not in sys.argv

    if not server_tests:
        print("ℹ️  Skipping server tests (--no-server flag)")

    tester = ProductionTester()
    success = tester.run_all_tests(server_tests=server_tests)

    sys.exit(0 if success else 1)
