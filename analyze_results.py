"""
Analyze and summarize the scraped nursing job data
"""

import json
import sys
from collections import Counter
from datetime import datetime

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

def analyze_json_file(filename):
    """Analyze a JSON output file from the scraper"""

    print("=" * 80)
    print(f"📊 ANALYZING: {filename}")
    print("=" * 80)

    try:
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)

        jobs = data.get('jobs', [])
        total_jobs = len(jobs)

        if total_jobs == 0:
            print("\n⚠️  No jobs found in this file!")
            return

        print(f"\n📈 OVERVIEW")
        print(f"   Scrape date: {data.get('scrape_date', 'Unknown')}")
        print(f"   Total jobs: {total_jobs}")
        print(f"   Jobs with emails: {data.get('jobs_with_emails', 0)} ({data.get('jobs_with_emails', 0)/total_jobs*100:.1f}%)")
        print(f"   Jobs with phones: {data.get('jobs_with_phones', 0)} ({data.get('jobs_with_phones', 0)/total_jobs*100:.1f}%)")
        print(f"   Unique companies: {data.get('unique_companies', 0)}")

        # Collect statistics
        all_emails = []
        all_phones = []
        all_companies = []
        cities = []
        with_salary = 0
        with_start_date = 0
        with_contact_person = 0

        for job in jobs:
            all_emails.extend(job.get('emails', []))
            all_phones.extend(job.get('phone_numbers', []))

            company = job.get('company_name', '')
            if company:
                all_companies.append(company)

            city = job.get('city', '')
            if city and city not in ['Stadt lädt', '']:
                cities.append(city)

            if job.get('salary'):
                with_salary += 1
            if job.get('start_date'):
                with_start_date += 1
            if job.get('contact_person'):
                with_contact_person += 1

        # Email statistics
        unique_emails = set(all_emails)
        print(f"\n📧 EMAIL STATISTICS")
        print(f"   Total emails found: {len(all_emails)}")
        print(f"   Unique emails: {len(unique_emails)}")

        if unique_emails:
            print(f"\n   Top email domains:")
            domains = [email.split('@')[1] for email in unique_emails if '@' in email]
            domain_counts = Counter(domains).most_common(10)
            for domain, count in domain_counts:
                print(f"      - {domain}: {count} email(s)")

            print(f"\n   📧 All unique emails:")
            for email in sorted(unique_emails)[:50]:  # Show first 50
                print(f"      - {email}")
            if len(unique_emails) > 50:
                print(f"      ... and {len(unique_emails) - 50} more")

        # Phone statistics
        unique_phones = set(all_phones)
        print(f"\n📞 PHONE STATISTICS")
        print(f"   Total phones found: {len(all_phones)}")
        print(f"   Unique phones: {len(unique_phones)}")

        if unique_phones:
            print(f"\n   Sample phone numbers:")
            for phone in list(unique_phones)[:10]:
                print(f"      - {phone}")

        # Company statistics
        print(f"\n🏢 COMPANY STATISTICS")
        company_counts = Counter(all_companies).most_common(15)
        print(f"   Top companies by job count:")
        for company, count in company_counts:
            if company:
                print(f"      - {company[:50]}: {count} job(s)")

        # Location statistics
        print(f"\n📍 LOCATION STATISTICS")
        city_counts = Counter(cities).most_common(15)
        print(f"   Top cities:")
        for city, count in city_counts:
            print(f"      - {city}: {count} job(s)")

        # Additional statistics
        print(f"\n📋 ADDITIONAL STATISTICS")
        print(f"   Jobs with salary info: {with_salary} ({with_salary/total_jobs*100:.1f}%)")
        print(f"   Jobs with start date: {with_start_date} ({with_start_date/total_jobs*100:.1f}%)")
        print(f"   Jobs with contact person: {with_contact_person} ({with_contact_person/total_jobs*100:.1f}%)")

        # Export emails to text file
        if unique_emails:
            email_filename = filename.replace('.json', '_emails.txt')
            with open(email_filename, 'w', encoding='utf-8') as f:
                for email in sorted(unique_emails):
                    f.write(email + '\n')
            print(f"\n💾 Emails exported to: {email_filename}")

        # Export companies with contact info to CSV-like format
        contact_filename = filename.replace('.json', '_contacts.txt')
        with open(contact_filename, 'w', encoding='utf-8') as f:
            f.write("Company Name\tEmail\tPhone\tLocation\tContact Person\n")
            for job in jobs:
                if job.get('emails') or job.get('phone_numbers'):
                    company = job.get('company_name', 'Unknown')
                    emails = '; '.join(job.get('emails', []))
                    phones = '; '.join(job.get('phone_numbers', []))
                    location = job.get('location', '')
                    contact = job.get('contact_person', '')
                    f.write(f"{company}\t{emails}\t{phones}\t{location}\t{contact}\n")
        print(f"💾 Contact info exported to: {contact_filename}")

        print("\n" + "=" * 80)
        print("✅ ANALYSIS COMPLETE!")
        print("=" * 80)

    except FileNotFoundError:
        print(f"\n❌ Error: File '{filename}' not found!")
        print("Please provide a valid JSON file from the scraper.")
    except json.JSONDecodeError:
        print(f"\n❌ Error: '{filename}' is not a valid JSON file!")
    except Exception as e:
        print(f"\n❌ Error analyzing file: {str(e)}")


def main():
    if len(sys.argv) > 1:
        filename = sys.argv[1]
    else:
        # Find the most recent JSON file
        import glob
        json_files = glob.glob("nursing_jobs_ausbildung_*.json")
        if not json_files:
            print("❌ No nursing job JSON files found in the current directory!")
            print("\nUsage: python analyze_results.py [filename.json]")
            print("   Or run the scraper first to generate data.")
            return

        # Get most recent file
        filename = max(json_files, key=lambda x: x)
        print(f"📂 Auto-detected most recent file: {filename}\n")

    analyze_json_file(filename)


if __name__ == "__main__":
    main()
