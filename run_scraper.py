"""
Simple runner script for the Ausbildung.de scraper
Configure your scraping preferences here
"""

from ausbildung_scraper_v2 import AusbildungScraperV2

def main():
    # Create scraper instance
    scraper = AusbildungScraperV2()

    # Optional: Customize nursing keywords
    # scraper.nursing_keywords = ['Pflegefachmann', 'Krankenpfleger']

    print("\n🚀 Starting Ausbildung.de Nursing Job Scraper")
    print("=" * 80)

    # Configuration
    MAX_JOBS_PER_KEYWORD = 20  # Adjust this number (10-50 recommended)
    SAVE_INTERMEDIATE = True    # Save progress every 10 jobs

    print(f"⚙️  Configuration:")
    print(f"   - Keywords: {len(scraper.nursing_keywords)} nursing-related terms")
    print(f"   - Max jobs per keyword: {MAX_JOBS_PER_KEYWORD}")
    print(f"   - Save intermediate results: {SAVE_INTERMEDIATE}")
    print(f"   - Total estimated max jobs: ~{len(scraper.nursing_keywords) * MAX_JOBS_PER_KEYWORD}")
    print("=" * 80)

    # Run the scraper
    results = scraper.run(
        max_jobs_per_keyword=MAX_JOBS_PER_KEYWORD,
        save_intermediate=SAVE_INTERMEDIATE
    )

    # Print summary
    print("\n" + "=" * 80)
    print("🎉 SCRAPING COMPLETED SUCCESSFULLY!")
    print("=" * 80)
    print(f"\n📈 Summary:")
    print(f"   Total jobs scraped: {len(results)}")
    print(f"   Jobs with email: {len([j for j in results if j['emails']])}")
    print(f"   Jobs with phone: {len([j for j in results if j['phone_numbers']])}")
    print(f"   Unique companies: {len(set(j['company_name'] for j in results if j['company_name']))}")

    # Show some sample emails found
    all_emails = set()
    for job in results:
        all_emails.update(job['emails'])

    if all_emails:
        print(f"\n📧 Sample emails found ({len(all_emails)} unique):")
        for email in list(all_emails)[:5]:
            print(f"   - {email}")
        if len(all_emails) > 5:
            print(f"   ... and {len(all_emails) - 5} more")

    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()
