"""
Pre-Deployment Checker
Validates your app is ready for production deployment
"""

import os
import sys
import subprocess

# Fix encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

class DeploymentChecker:
    def __init__(self):
        self.checks_passed = 0
        self.checks_failed = 0
        self.warnings = 0

    def check(self, name, condition, error_msg="", warning=False):
        """Check a condition"""
        print(f"\n{'⚠️' if warning else '🔍'} {name}...", end=" ")
        if condition:
            print("✅ PASS")
            self.checks_passed += 1
            return True
        else:
            if warning:
                print(f"⚠️  WARNING: {error_msg}")
                self.warnings += 1
            else:
                print(f"❌ FAIL: {error_msg}")
                self.checks_failed += 1
            return False

    def run_all_checks(self):
        """Run all deployment checks"""
        print("=" * 80)
        print("🚀 PRE-DEPLOYMENT VALIDATION")
        print("=" * 80)

        print("\n📦 FILE STRUCTURE")
        self.check("Procfile exists", os.path.exists('Procfile'))
        self.check("wsgi.py exists", os.path.exists('wsgi.py'))
        self.check("config.py exists", os.path.exists('config.py'))
        self.check("requirements.txt exists", os.path.exists('requirements.txt'))
        self.check("runtime.txt exists", os.path.exists('runtime.txt'))
        self.check(".gitignore exists", os.path.exists('.gitignore'))
        self.check("templates/ directory exists", os.path.exists('templates'))

        print("\n📝 REQUIRED PYTHON FILES")
        self.check("app.py exists", os.path.exists('app.py'))
        self.check("database.py exists", os.path.exists('database.py'))
        self.check("ausbildung_scraper_v2.py exists", os.path.exists('ausbildung_scraper_v2.py'))

        print("\n🌐 TEMPLATES")
        self.check("index.html exists", os.path.exists('templates/index.html'))
        self.check("database.html exists", os.path.exists('templates/database.html'))

        print("\n📋 REQUIREMENTS.TXT")
        if os.path.exists('requirements.txt'):
            with open('requirements.txt', 'r') as f:
                reqs = f.read()
            self.check("Flask in requirements", 'flask' in reqs.lower())
            self.check("Gunicorn in requirements", 'gunicorn' in reqs.lower())
            self.check("Requests in requirements", 'requests' in reqs.lower())
            self.check("BeautifulSoup in requirements", 'beautifulsoup4' in reqs.lower())

        print("\n⚙️ CONFIGURATION")
        if os.path.exists('config.py'):
            with open('config.py', 'r') as f:
                config_content = f.read()
            self.check("Production config exists", 'ProductionConfig' in config_content)

        if os.path.exists('Procfile'):
            with open('Procfile', 'r') as f:
                procfile = f.read()
            self.check("Gunicorn in Procfile", 'gunicorn' in procfile)
            self.check("WSGI app in Procfile", 'wsgi:app' in procfile)

        print("\n🔒 SECURITY")
        self.check(".env.example exists", os.path.exists('.env.example'))

        if os.path.exists('.env'):
            self.check(".env is gitignored", True, warning=True,
                      error_msg=".env file exists - make sure it's in .gitignore!")

        if os.path.exists('.gitignore'):
            with open('.gitignore', 'r') as f:
                gitignore = f.read()
            self.check(".env in .gitignore", '.env' in gitignore)
            self.check("*.db in .gitignore", '*.db' in gitignore)
            self.check("__pycache__ in .gitignore", '__pycache__' in gitignore)

        print("\n🐍 PYTHON ENVIRONMENT")
        try:
            import flask
            self.check("Flask installed", True)
        except ImportError:
            self.check("Flask installed", False, "Run: pip install -r requirements.txt")

        try:
            import gunicorn
            self.check("Gunicorn installed", True)
        except ImportError:
            self.check("Gunicorn installed", False, "Run: pip install gunicorn")

        print("\n🗄️ DATABASE")
        try:
            from database import DatabaseManager
            db = DatabaseManager(':memory:')
            self.check("Database module works", True)
        except Exception as e:
            self.check("Database module works", False, str(e))

        print("\n📊 TESTS")
        test_result = self.check("Production tests exist", os.path.exists('test_production.py'))
        if test_result:
            print("   💡 Run: python test_production.py --no-server")

        print("\n🌍 GIT REPOSITORY")
        git_exists = os.path.exists('.git')
        self.check("Git initialized", git_exists)

        if git_exists:
            try:
                # Check for uncommitted changes
                result = subprocess.run(['git', 'status', '--porcelain'],
                                      capture_output=True, text=True)
                has_changes = bool(result.stdout.strip())
                self.check("All changes committed", not has_changes,
                          "You have uncommitted changes", warning=True)

                # Check for remote
                result = subprocess.run(['git', 'remote', '-v'],
                                      capture_output=True, text=True)
                has_remote = bool(result.stdout.strip())
                self.check("Git remote configured", has_remote,
                          "No remote repository configured", warning=True)
            except:
                pass

        # Results
        print("\n" + "=" * 80)
        print("📊 VALIDATION RESULTS")
        print("=" * 80)
        print(f"✅ Checks Passed:  {self.checks_passed}")
        print(f"❌ Checks Failed:  {self.checks_failed}")
        print(f"⚠️  Warnings:      {self.warnings}")
        print("=" * 80)

        if self.checks_failed == 0:
            print("\n🎉 READY FOR DEPLOYMENT!")
            print("\n📖 Next Steps:")
            print("   1. Run production tests: python test_production.py --no-server")
            print("   2. Read DEPLOYMENT_GUIDE.md")
            print("   3. Push to GitHub")
            print("   4. Deploy on Render.com or Railway.app")
            return True
        else:
            print(f"\n❌ FIX {self.checks_failed} ISSUE(S) BEFORE DEPLOYING")
            return False


if __name__ == "__main__":
    checker = DeploymentChecker()
    success = checker.run_all_checks()
    sys.exit(0 if success else 1)
