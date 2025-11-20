"""
Git Push Troubleshooter
Diagnoses common Git push problems and provides solutions
"""

import subprocess
import sys
import os

# Fix encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

def run_command(cmd):
    """Run a command and return output"""
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
        return result.returncode, result.stdout, result.stderr
    except Exception as e:
        return -1, "", str(e)

print("=" * 80)
print("🔍 GIT PUSH TROUBLESHOOTER")
print("=" * 80)

# Check 1: Git installed?
print("\n📦 Checking if Git is installed...")
code, out, err = run_command("git --version")
if code != 0:
    print("❌ Git is NOT installed!")
    print("\n💡 SOLUTION:")
    print("   1. Download Git: https://git-scm.com/download/win")
    print("   2. Install with default settings")
    print("   3. Restart terminal and try again")
    sys.exit(1)
else:
    print(f"✅ Git is installed: {out.strip()}")

# Check 2: In a git repository?
print("\n📂 Checking if you're in a Git repository...")
if not os.path.exists('.git'):
    print("❌ Not a Git repository!")
    print("\n💡 SOLUTION:")
    print("   Run: git init")
    sys.exit(1)
else:
    print("✅ Git repository exists")

# Check 3: Git config
print("\n⚙️ Checking Git configuration...")
code, out, err = run_command("git config user.name")
if not out.strip():
    print("⚠️ Git user.name not set!")
    print("\n💡 SOLUTION:")
    print('   Run: git config --global user.name "Your Name"')
else:
    print(f"✅ Git user.name: {out.strip()}")

code, out, err = run_command("git config user.email")
if not out.strip():
    print("⚠️ Git user.email not set!")
    print("\n💡 SOLUTION:")
    print('   Run: git config --global user.email "your.email@example.com"')
else:
    print(f"✅ Git user.email: {out.strip()}")

# Check 4: Remote configured?
print("\n🌐 Checking Git remote...")
code, out, err = run_command("git remote -v")
if not out.strip():
    print("❌ No remote repository configured!")
    print("\n💡 SOLUTION:")
    print("   You need to add a GitHub remote:")
    print("   1. Create repository on GitHub: https://github.com/new")
    print("   2. Run: git remote add origin https://github.com/YOUR_USERNAME/ausbildung-scraper.git")
    print("   3. Run: git push -u origin main")
else:
    print("✅ Remote configured:")
    for line in out.strip().split('\n'):
        print(f"   {line}")

# Check 5: Uncommitted changes?
print("\n📝 Checking for uncommitted changes...")
code, out, err = run_command("git status --porcelain")
if out.strip():
    print("⚠️ You have uncommitted changes!")
    print("\n💡 SOLUTION:")
    print("   Run these commands:")
    print("   git add .")
    print('   git commit -m "Production ready"')
else:
    print("✅ All changes committed")

# Check 6: Try to identify the error
print("\n🔍 Checking last Git operation...")
code, out, err = run_command("git push -u origin main --dry-run 2>&1")

print("\n" + "=" * 80)
print("📊 DIAGNOSIS COMPLETE")
print("=" * 80)

# Provide specific solutions based on common errors
print("\n🎯 COMMON ISSUES & SOLUTIONS:")
print("-" * 80)

print("\n1️⃣ AUTHENTICATION FAILED")
print("   Problem: GitHub requires a token, not a password")
print("   Solution:")
print("   a) Generate Personal Access Token:")
print("      - Go to: https://github.com/settings/tokens")
print("      - Click: 'Generate new token (classic)'")
print("      - Select scope: 'repo'")
print("      - Copy the token")
print("   b) When git asks for password, paste the TOKEN")

print("\n2️⃣ NO GITHUB REPOSITORY")
print("   Problem: You haven't created a repository on GitHub")
print("   Solution:")
print("   a) Go to: https://github.com/new")
print("   b) Create repository: ausbildung-scraper")
print("   c) Don't initialize with README")
print("   d) Copy the repository URL")
print("   e) Run: git remote add origin <URL>")
print("   f) Run: git push -u origin main")

print("\n3️⃣ ALTERNATIVE: USE GITHUB DESKTOP")
print("   If command line is too difficult:")
print("   a) Download: https://desktop.github.com/")
print("   b) Install GitHub Desktop")
print("   c) Sign in to GitHub")
print("   d) Add your repository folder")
print("   e) Publish to GitHub with one click!")

print("\n4️⃣ ALTERNATIVE: UPLOAD ZIP TO GITHUB")
print("   If Git is too complex:")
print("   a) Create repository on GitHub")
print("   b) Click: 'uploading an existing file'")
print("   c) Drag all your files (or zip them)")
print("   d) Commit directly on GitHub")

print("\n5️⃣ ALTERNATIVE: USE VS CODE")
print("   If you have VS Code:")
print("   a) Open folder in VS Code")
print("   b) Click Source Control icon (left sidebar)")
print("   c) Click 'Publish to GitHub'")
print("   d) Choose public/private")
print("   e) Done!")

print("\n" + "=" * 80)
print("💡 EASIEST SOLUTIONS:")
print("=" * 80)
print("\n🥇 GitHub Desktop (Recommended for beginners)")
print("   Download: https://desktop.github.com/")
print("   No command line needed!")

print("\n🥈 VS Code (If you have it)")
print("   Built-in Git support, one-click publish")

print("\n🥉 Create Manual ZIP")
print("   I can create a ZIP file you can upload directly")

print("\n" + "=" * 80)
print("\n❓ What would you like to do?")
print("   1. Try GitHub Desktop (easiest)")
print("   2. Get step-by-step command line help")
print("   3. Create a ZIP file to upload manually")
print("   4. Try VS Code Git integration")
print("=" * 80)
