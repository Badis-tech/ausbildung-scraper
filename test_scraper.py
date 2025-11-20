"""
Test script for the Ausbildung scraper with limited scope
"""
from ausbildung_scraper import AusbildungScraper

if __name__ == "__main__":
    print("Starting test scraper with limited scope...")
    scraper = AusbildungScraper()

    # Test with just one keyword and limited jobs
    scraper.nursing_keywords = ['Pflegefachmann']  # Test with one keyword only

    # Run with very limited scope for testing
    scraper.run(max_jobs_per_keyword=3, max_pages=1)

    print("\nTest completed!")
