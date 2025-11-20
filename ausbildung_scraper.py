"""
Ausbildung.de Nursing Job Scraper
Scrapes nursing-related job offers and extracts comprehensive information
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import re
import sys
from urllib.parse import urljoin, quote
from datetime import datetime

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

class AusbildungScraper:
    def __init__(self):
        self.base_url = "https://www.ausbildung.de"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'de-DE,de;q=0.9,en-US;q=0.8,en;q=0.7',
            'Connection': 'keep-alive',
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.results = []

        # Nursing-related keywords
        self.nursing_keywords = [
            'Pflege', 'Krankenpfleger', 'Altenpfleger', 'Pflegefachmann',
            'Pflegefachfrau', 'Gesundheits', 'Krankenschwester',
            'Pflegeassistent', 'Pflegehelfer', 'Heilerziehungspfleger'
        ]

    def extract_email_from_text(self, text):
        """Extract email addresses from text using regex"""
        if not text:
            return []
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        return list(set(emails))  # Remove duplicates

    def extract_phone_from_text(self, text):
        """Extract phone numbers from text"""
        if not text:
            return []
        # German phone number patterns
        phone_patterns = [
            r'\+49[\s\-]?\d{2,4}[\s\-]?\d{3,}[\s\-]?\d{3,}',
            r'0\d{2,4}[\s\-/]?\d{3,}[\s\-/]?\d{3,}',
            r'\(\+49\)[\s\-]?\d{2,4}[\s\-]?\d{3,}[\s\-]?\d{3,}'
        ]
        phones = []
        for pattern in phone_patterns:
            phones.extend(re.findall(pattern, text))
        return list(set(phones))

    def search_nursing_jobs(self, keyword, page=1, max_pages=5):
        """Search for nursing jobs using specific keywords"""
        print(f"\n🔍 Searching for: {keyword} (Page {page}/{max_pages})")

        search_url = f"{self.base_url}/suche/?form_main_search[what]={quote(keyword)}"

        try:
            response = self.session.get(search_url, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')

            # Find all job listing cards/links
            job_links = []

            # Method 1: Look for links to /stellen/ pages
            for link in soup.find_all('a', href=True):
                href = link.get('href', '')
                if '/stellen/' in href and href not in job_links:
                    full_url = urljoin(self.base_url, href)
                    if full_url not in job_links:
                        job_links.append(full_url)

            # Method 2: Look for job cards with specific classes
            job_cards = soup.find_all(['div', 'article'], class_=re.compile(r'job|vacancy|stelle|card', re.I))
            for card in job_cards:
                link = card.find('a', href=re.compile(r'/stellen/'))
                if link:
                    full_url = urljoin(self.base_url, link.get('href'))
                    if full_url not in job_links:
                        job_links.append(full_url)

            print(f"✓ Found {len(job_links)} job listings on this page")

            return job_links

        except Exception as e:
            print(f"❌ Error searching for {keyword}: {str(e)}")
            return []

    def scrape_job_details(self, job_url):
        """Scrape detailed information from a single job posting"""
        print(f"  📄 Scraping: {job_url[:80]}...")

        try:
            response = self.session.get(job_url, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')

            # Get all text content for email/phone extraction
            page_text = soup.get_text()

            job_data = {
                'url': job_url,
                'scraped_at': datetime.now().isoformat(),

                # Basic Information
                'title': '',
                'company_name': '',
                'company_logo_url': '',

                # Location Information
                'location': '',
                'city': '',
                'postal_code': '',
                'address': '',

                # Job Details
                'description': '',
                'start_date': '',
                'duration': '',
                'vacancy_count': '',
                'profession': '',

                # Contact Information
                'emails': [],
                'phone_numbers': [],
                'website': '',
                'contact_person': '',

                # Application Information
                'application_methods': [],
                'application_url': '',
                'application_deadline': '',

                # Additional Fields
                'requirements': '',
                'benefits': '',
                'salary': '',
                'education_level': '',
                'contract_type': '',
            }

            # Extract title
            title_selectors = ['h1', '.job-title', '.vacancy-title', '[class*="title"]']
            for selector in title_selectors:
                title_elem = soup.select_one(selector)
                if title_elem and title_elem.get_text(strip=True):
                    job_data['title'] = title_elem.get_text(strip=True)
                    break

            # Extract company name
            company_selectors = [
                '.company-name', '.corporation-name', '[class*="company"]',
                '[class*="corporation"]', '[itemprop="hiringOrganization"]'
            ]
            for selector in company_selectors:
                company_elem = soup.select_one(selector)
                if company_elem:
                    job_data['company_name'] = company_elem.get_text(strip=True)
                    break

            # If company name not found, try to extract from URL or page
            if not job_data['company_name']:
                # Try to find it in the URL
                url_parts = job_url.split('bei-')
                if len(url_parts) > 1:
                    company_part = url_parts[1].split('-in-')[0]
                    job_data['company_name'] = company_part.replace('-', ' ').title()

            # Extract company logo
            logo_elem = soup.find('img', {'class': re.compile(r'logo|company', re.I)})
            if logo_elem and logo_elem.get('src'):
                job_data['company_logo_url'] = urljoin(self.base_url, logo_elem.get('src'))

            # Extract location
            location_selectors = [
                '.location', '.job-location', '[class*="location"]',
                '[itemprop="jobLocation"]', '[class*="place"]'
            ]
            for selector in location_selectors:
                loc_elem = soup.select_one(selector)
                if loc_elem:
                    location_text = loc_elem.get_text(strip=True)
                    job_data['location'] = location_text

                    # Try to extract postal code and city
                    postal_match = re.search(r'(\d{5})\s+(.+)', location_text)
                    if postal_match:
                        job_data['postal_code'] = postal_match.group(1)
                        job_data['city'] = postal_match.group(2)
                    else:
                        job_data['city'] = location_text
                    break

            # Extract description
            desc_selectors = [
                '.job-description', '.description', '[class*="description"]',
                '.content', '[itemprop="description"]'
            ]
            for selector in desc_selectors:
                desc_elem = soup.select_one(selector)
                if desc_elem:
                    job_data['description'] = desc_elem.get_text(strip=True)[:1000]  # Limit length
                    break

            # Extract start date
            date_patterns = [
                r'Start(?:datum)?:?\s*(\d{2}\.\d{2}\.\d{4})',
                r'Beginn:?\s*(\d{2}\.\d{2}\.\d{4})',
                r'ab\s+(\d{2}\.\d{2}\.\d{4})',
                r'(\d{2}\.\d{2}\.\d{4})'
            ]
            for pattern in date_patterns:
                date_match = re.search(pattern, page_text)
                if date_match:
                    job_data['start_date'] = date_match.group(1)
                    break

            # Extract vacancy count
            vacancy_match = re.search(r'(\d+)\s+(?:freie?|offene?)\s+(?:Stelle|Platz|Position)', page_text, re.I)
            if vacancy_match:
                job_data['vacancy_count'] = vacancy_match.group(1)

            # Extract emails
            job_data['emails'] = self.extract_email_from_text(page_text)

            # Extract phone numbers
            job_data['phone_numbers'] = self.extract_phone_from_text(page_text)

            # Extract application methods
            if 'online' in page_text.lower() or soup.find('button', text=re.compile(r'online.*bewerben', re.I)):
                job_data['application_methods'].append('online')
            if 'e-mail' in page_text.lower() or 'email' in page_text.lower():
                job_data['application_methods'].append('email')
            if any(email in page_text for email in job_data['emails']):
                if 'email' not in job_data['application_methods']:
                    job_data['application_methods'].append('email')

            # Extract application URL
            apply_button = soup.find(['a', 'button'], text=re.compile(r'bewerben|apply', re.I))
            if apply_button and apply_button.get('href'):
                job_data['application_url'] = urljoin(self.base_url, apply_button.get('href'))

            # Extract contact person
            contact_patterns = [
                r'Ansprechpartner(?:in)?:?\s*([^\n\r]+)',
                r'Kontakt(?:person)?:?\s*([^\n\r]+)',
                r'Bei Fragen wenden Sie sich an:?\s*([^\n\r]+)'
            ]
            for pattern in contact_patterns:
                contact_match = re.search(pattern, page_text)
                if contact_match:
                    contact_text = contact_match.group(1).strip()
                    if len(contact_text) < 100:  # Reasonable length for a name
                        job_data['contact_person'] = contact_text
                        break

            # Extract requirements
            req_section = soup.find(['div', 'section'], text=re.compile(r'Voraussetzung|Anforderung|Requirements', re.I))
            if req_section:
                job_data['requirements'] = req_section.get_text(strip=True)[:500]

            # Extract benefits
            benefits_section = soup.find(['div', 'section'], text=re.compile(r'Benefit|Vorteil|Wir bieten', re.I))
            if benefits_section:
                job_data['benefits'] = benefits_section.get_text(strip=True)[:500]

            # Extract salary information
            salary_patterns = [
                r'Vergütung:?\s*([^\n\r]+)',
                r'Gehalt:?\s*([^\n\r]+)',
                r'(\d+(?:\.\d+)?)\s*€',
                r'€\s*(\d+(?:\.\d+)?)'
            ]
            for pattern in salary_patterns:
                salary_match = re.search(pattern, page_text)
                if salary_match:
                    job_data['salary'] = salary_match.group(1).strip()
                    break

            print(f"  ✓ Extracted: {job_data['company_name']} - {job_data['title'][:50]}")
            if job_data['emails']:
                print(f"    📧 Found {len(job_data['emails'])} email(s): {', '.join(job_data['emails'])}")

            return job_data

        except Exception as e:
            print(f"  ❌ Error scraping job details: {str(e)}")
            return None

    def run(self, max_jobs_per_keyword=20, max_pages=3):
        """Run the scraper for all nursing keywords"""
        print("=" * 80)
        print("🏥 AUSBILDUNG.DE NURSING JOB SCRAPER")
        print("=" * 80)

        all_job_urls = set()

        # Search for each nursing keyword
        for keyword in self.nursing_keywords:
            job_urls = self.search_nursing_jobs(keyword, max_pages=max_pages)
            all_job_urls.update(job_urls[:max_jobs_per_keyword])
            time.sleep(2)  # Be polite to the server

        print(f"\n📊 Total unique job URLs found: {len(all_job_urls)}")
        print("=" * 80)
        print("\n🔄 Starting detailed scraping...\n")

        # Scrape details for each job
        for i, job_url in enumerate(all_job_urls, 1):
            print(f"\n[{i}/{len(all_job_urls)}]")
            job_data = self.scrape_job_details(job_url)

            if job_data:
                self.results.append(job_data)

            time.sleep(1.5)  # Be polite to the server

        # Save results
        self.save_results()

        return self.results

    def save_results(self):
        """Save results to JSON file"""
        filename = f"nursing_jobs_ausbildung_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump({
                'scrape_date': datetime.now().isoformat(),
                'total_jobs': len(self.results),
                'jobs_with_emails': len([j for j in self.results if j['emails']]),
                'jobs': self.results
            }, f, ensure_ascii=False, indent=2)

        print("\n" + "=" * 80)
        print(f"✅ SCRAPING COMPLETE!")
        print("=" * 80)
        print(f"📁 Results saved to: {filename}")
        print(f"📊 Total jobs scraped: {len(self.results)}")
        print(f"📧 Jobs with emails: {len([j for j in self.results if j['emails']])}")
        print(f"🏢 Unique companies: {len(set(j['company_name'] for j in self.results if j['company_name']))}")
        print("=" * 80)


if __name__ == "__main__":
    scraper = AusbildungScraper()

    # Run with configurable limits
    # Adjust max_jobs_per_keyword and max_pages as needed
    scraper.run(max_jobs_per_keyword=10, max_pages=2)
