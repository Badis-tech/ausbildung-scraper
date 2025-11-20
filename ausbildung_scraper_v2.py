"""
Ausbildung.de Nursing Job Scraper V2
Enhanced version with better data extraction and API support
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import re
import sys
from urllib.parse import urljoin, quote, urlparse, parse_qs
from datetime import datetime

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

class AusbildungScraperV2:
    def __init__(self):
        self.base_url = "https://www.ausbildung.de"
        self.api_url = "https://www.ausbildung.de/api"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'de-DE,de;q=0.9,en-US;q=0.8,en;q=0.7',
            'Connection': 'keep-alive',
            'Referer': 'https://www.ausbildung.de/',
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.results = []

        # Nursing-related keywords
        self.nursing_keywords = [
            'Pflegefachmann', 'Pflegefachfrau', 'Pflege',
            'Krankenpfleger', 'Altenpfleger', 'Gesundheits',
            'Pflegeassistent', 'Pflegehelfer'
        ]

    def extract_email_from_text(self, text):
        """Extract email addresses from text using regex"""
        if not text:
            return []
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        # Filter out common false positives
        emails = [e for e in emails if not e.endswith(('.png', '.jpg', '.gif'))]
        return list(set(emails))

    def extract_phone_from_text(self, text):
        """Extract phone numbers from text"""
        if not text:
            return []
        phone_patterns = [
            r'\+49[\s\-]?\(?\d{2,4}\)?[\s\-]?\d{3,}[\s\-]?\d{3,}',
            r'0\d{2,4}[\s\-/]?\d{3,}[\s\-/]?\d{3,}',
            r'\(\+49\)[\s\-]?\d{2,4}[\s\-]?\d{3,}[\s\-]?\d{3,}'
        ]
        phones = []
        for pattern in phone_patterns:
            phones.extend(re.findall(pattern, text))
        return list(set(phones))

    def extract_company_from_url(self, url):
        """Extract company name from the job URL"""
        try:
            # Pattern: .../bei-[company-name]-in-...
            match = re.search(r'/bei-([^/]+?)-in-', url)
            if match:
                company = match.group(1).replace('-', ' ').title()
                # Clean up common patterns
                company = re.sub(r'\s+(Gmbh|Ag|Eg|Kg)\b', lambda m: ' ' + m.group(1).upper(), company)
                return company
        except:
            pass
        return ""

    def search_nursing_jobs(self, keyword, max_results=50):
        """Search for nursing jobs using the search API or page scraping"""
        print(f"\n🔍 Searching for: {keyword}")

        search_url = f"{self.base_url}/suche/?form_main_search[what]={quote(keyword)}"
        job_urls = set()

        try:
            response = self.session.get(search_url, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')

            # Method 1: Extract from script/JSON data
            scripts = soup.find_all('script', type='application/ld+json')
            for script in scripts:
                try:
                    data = json.loads(script.string)
                    if isinstance(data, dict) and data.get('@type') == 'JobPosting':
                        url = data.get('url', '')
                        if url:
                            job_urls.add(urljoin(self.base_url, url))
                    elif isinstance(data, list):
                        for item in data:
                            if isinstance(item, dict) and item.get('@type') == 'JobPosting':
                                url = item.get('url', '')
                                if url:
                                    job_urls.add(urljoin(self.base_url, url))
                except:
                    pass

            # Method 2: Extract from HTML links
            for link in soup.find_all('a', href=True):
                href = link.get('href', '')
                if '/stellen/' in href and len(href.split('/')) >= 3:
                    full_url = urljoin(self.base_url, href)
                    # Only add if it looks like a job posting (has UUID)
                    if re.search(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', full_url):
                        job_urls.add(full_url)

            job_urls = list(job_urls)[:max_results]
            print(f"✓ Found {len(job_urls)} unique job listings")

            return job_urls

        except Exception as e:
            print(f"❌ Error searching for {keyword}: {str(e)}")
            return []

    def scrape_job_details(self, job_url):
        """Scrape detailed information from a single job posting"""
        print(f"  📄 Scraping job details...")

        try:
            response = self.session.get(job_url, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            page_text = soup.get_text(separator=' ')

            job_data = {
                'url': job_url,
                'scraped_at': datetime.now().isoformat(),
                'title': '',
                'company_name': '',
                'company_logo_url': '',
                'location': '',
                'city': '',
                'postal_code': '',
                'address': '',
                'description': '',
                'start_date': '',
                'duration': '',
                'vacancy_count': '',
                'profession': '',
                'emails': [],
                'phone_numbers': [],
                'website': '',
                'contact_person': '',
                'application_methods': [],
                'application_url': '',
                'application_deadline': '',
                'requirements': '',
                'benefits': '',
                'salary': '',
                'education_level': '',
                'contract_type': '',
            }

            # Try to extract from JSON-LD structured data
            json_ld_data = soup.find('script', type='application/ld+json')
            if json_ld_data:
                try:
                    ld_data = json.loads(json_ld_data.string)
                    if isinstance(ld_data, dict) and ld_data.get('@type') == 'JobPosting':
                        job_data['title'] = ld_data.get('title', '')

                        hiring_org = ld_data.get('hiringOrganization', {})
                        if isinstance(hiring_org, dict):
                            job_data['company_name'] = hiring_org.get('name', '')
                            job_data['company_logo_url'] = hiring_org.get('logo', '')

                        job_location = ld_data.get('jobLocation', {})
                        if isinstance(job_location, dict):
                            address = job_location.get('address', {})
                            if isinstance(address, dict):
                                job_data['city'] = address.get('addressLocality', '')
                                job_data['postal_code'] = address.get('postalCode', '')
                                job_data['location'] = f"{job_data['postal_code']} {job_data['city']}".strip()

                        job_data['description'] = ld_data.get('description', '')[:2000]
                        job_data['start_date'] = ld_data.get('jobStartDate', '')

                except Exception as e:
                    print(f"  ⚠ Could not parse JSON-LD: {e}")

            # Fallback: HTML scraping
            if not job_data['title']:
                title_elem = soup.find('h1')
                if title_elem:
                    job_data['title'] = title_elem.get_text(strip=True)

            if not job_data['company_name']:
                # Try various selectors
                company_elem = soup.select_one('[itemprop="hiringOrganization"], .company-name, [class*="company"]')
                if company_elem:
                    company_text = company_elem.get_text(strip=True)
                    # Clean up common UI elements
                    company_text = re.sub(r'(Ausbildung \d+|Azubis finden|Für Lehrer)', '', company_text).strip()
                    if company_text:
                        job_data['company_name'] = company_text

            # If still no company name, extract from URL
            if not job_data['company_name']:
                job_data['company_name'] = self.extract_company_from_url(job_url)

            # Extract logo
            if not job_data['company_logo_url']:
                logo_elem = soup.select_one('img[class*="logo"], [class*="corporation"] img, [itemprop="image"]')
                if logo_elem and logo_elem.get('src'):
                    src = logo_elem.get('src')
                    if src.startswith('http') or src.startswith('//'):
                        job_data['company_logo_url'] = src
                    else:
                        job_data['company_logo_url'] = urljoin(self.base_url, src)

            # Extract location if not found
            if not job_data['location']:
                loc_elem = soup.select_one('[itemprop="jobLocation"], .location, [class*="location"]')
                if loc_elem:
                    location_text = loc_elem.get_text(strip=True)
                    # Clean up dynamic text
                    location_text = re.sub(r'Stadt lädt|lädt\.\.\.', '', location_text).strip()
                    if location_text and location_text not in ['', 'Stadt']:
                        job_data['location'] = location_text
                        # Extract postal code and city
                        postal_match = re.search(r'(\d{5})\s+(.+)', location_text)
                        if postal_match:
                            job_data['postal_code'] = postal_match.group(1)
                            job_data['city'] = postal_match.group(2)

            # Extract description if not found
            if not job_data['description'] or len(job_data['description']) < 100:
                desc_elem = soup.select_one('[itemprop="description"], .description, [class*="description"], .job-content')
                if desc_elem:
                    desc_text = desc_elem.get_text(strip=True)
                    # Filter out UI elements
                    desc_text = re.sub(r'Profil einmal ausfüllen.*bewerben', '', desc_text)
                    if len(desc_text) > 100:
                        job_data['description'] = desc_text[:2000]

            # Extract emails
            job_data['emails'] = self.extract_email_from_text(page_text)

            # Extract phone numbers
            job_data['phone_numbers'] = self.extract_phone_from_text(page_text)

            # Extract start date
            if not job_data['start_date']:
                date_patterns = [
                    r'(?:Start|Beginn|ab)(?:datum)?:?\s*(\d{2}\.\d{2}\.\d{4})',
                    r'(\d{2}\.\d{2}\.\d{4})',
                    r'(\d{4}-\d{2}-\d{2})'
                ]
                for pattern in date_patterns:
                    date_match = re.search(pattern, page_text)
                    if date_match:
                        job_data['start_date'] = date_match.group(1)
                        break

            # Extract contact person
            contact_patterns = [
                r'(?:Ansprechpartner|Kontakt|Contact)(?:in|person)?:?\s*([A-ZÄÖÜ][a-zäöüß]+\s+[A-ZÄÖÜ][a-zäöüß]+)',
                r'([A-ZÄÖÜ][a-zäöüß]+\s+[A-ZÄÖÜ][a-zäöüß]+)(?:\s+freut sich)'
            ]
            for pattern in contact_patterns:
                contact_match = re.search(pattern, page_text)
                if contact_match:
                    contact_name = contact_match.group(1).strip()
                    # Filter out common false positives
                    if not any(word in contact_name.lower() for word in ['fachbereich', 'karriere', 'service', 'team']):
                        job_data['contact_person'] = contact_name
                        break

            # Extract application URL
            apply_link = soup.find('a', href=True, text=re.compile(r'bewerben|apply', re.I))
            if not apply_link:
                apply_link = soup.find('a', {'class': re.compile(r'apply|bewerb', re.I)})
            if apply_link:
                href = apply_link.get('href', '')
                if href:
                    job_data['application_url'] = href if href.startswith('http') else urljoin(self.base_url, href)

            # Determine application methods
            if job_data['emails']:
                job_data['application_methods'].append('email')
            if job_data['application_url']:
                if 'mailto:' in job_data['application_url']:
                    if 'email' not in job_data['application_methods']:
                        job_data['application_methods'].append('email')
                else:
                    job_data['application_methods'].append('online')

            # Extract salary
            salary_patterns = [
                r'(?:Vergütung|Gehalt|Ausbildungsvergütung):?\s*([^\n\r.]{5,100})',
                r'(\d+(?:\.\d+)?(?:,\d+)?\s*€)',
                r'€\s*(\d+(?:\.\d+)?(?:,\d+)?)'
            ]
            for pattern in salary_patterns:
                salary_match = re.search(pattern, page_text)
                if salary_match:
                    salary_text = salary_match.group(1).strip()
                    if len(salary_text) < 200:
                        job_data['salary'] = salary_text
                        break

            # Extract vacancy count
            vacancy_match = re.search(r'(\d+)\s+(?:freie?|offene?)\s+(?:Stelle|Platz|Position)', page_text, re.I)
            if vacancy_match:
                job_data['vacancy_count'] = vacancy_match.group(1)

            # Print summary
            print(f"  ✓ {job_data['company_name'][:40]} - {job_data['title'][:40]}")
            if job_data['emails']:
                print(f"    📧 {len(job_data['emails'])} email(s): {', '.join(job_data['emails'][:2])}")
            if job_data['phone_numbers']:
                print(f"    📞 {len(job_data['phone_numbers'])} phone(s)")

            return job_data

        except Exception as e:
            print(f"  ❌ Error: {str(e)}")
            return None

    def run(self, max_jobs_per_keyword=30, save_intermediate=True):
        """Run the scraper for all nursing keywords"""
        print("=" * 80)
        print("🏥 AUSBILDUNG.DE NURSING JOB SCRAPER V2")
        print("=" * 80)

        all_job_urls = set()

        # Search for each nursing keyword
        for keyword in self.nursing_keywords:
            job_urls = self.search_nursing_jobs(keyword, max_results=max_jobs_per_keyword)
            all_job_urls.update(job_urls)
            time.sleep(1.5)

        print(f"\n📊 Total unique job URLs: {len(all_job_urls)}")
        print("=" * 80)
        print("\n🔄 Scraping job details...\n")

        # Scrape details
        for i, job_url in enumerate(all_job_urls, 1):
            print(f"\n[{i}/{len(all_job_urls)}]")
            job_data = self.scrape_job_details(job_url)

            if job_data:
                self.results.append(job_data)

                # Save intermediate results every 10 jobs
                if save_intermediate and i % 10 == 0:
                    self.save_results(suffix=f"_partial_{i}")

            time.sleep(1)  # Be polite

        # Save final results
        self.save_results()

        return self.results

    def save_results(self, suffix=''):
        """Save results to JSON file"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"nursing_jobs_ausbildung_{timestamp}{suffix}.json"

        output_data = {
            'scrape_date': datetime.now().isoformat(),
            'total_jobs': len(self.results),
            'jobs_with_emails': len([j for j in self.results if j['emails']]),
            'jobs_with_phones': len([j for j in self.results if j['phone_numbers']]),
            'unique_companies': len(set(j['company_name'] for j in self.results if j['company_name'])),
            'jobs': self.results
        }

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)

        print(f"\n{'=' * 80}")
        print(f"✅ Results saved to: {filename}")
        print(f"📊 Total jobs: {output_data['total_jobs']}")
        print(f"📧 With emails: {output_data['jobs_with_emails']}")
        print(f"📞 With phones: {output_data['jobs_with_phones']}")
        print(f"🏢 Unique companies: {output_data['unique_companies']}")
        print(f"{'=' * 80}")

        return filename


if __name__ == "__main__":
    scraper = AusbildungScraperV2()
    # Run with moderate limits - adjust as needed
    scraper.run(max_jobs_per_keyword=20, save_intermediate=True)
