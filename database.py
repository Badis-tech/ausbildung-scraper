"""
Database Manager for Ausbildung.de Scraper
SQLite database with advanced search and filtering
"""

import sqlite3
import json
import sys
from datetime import datetime
from typing import List, Dict, Optional, Tuple
import os

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

class DatabaseManager:
    def __init__(self, db_path='nursing_jobs.db'):
        self.db_path = db_path
        self.init_database()

    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        return conn

    def init_database(self):
        """Initialize database schema"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Jobs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                title TEXT,
                company_name TEXT,
                company_logo_url TEXT,
                location TEXT,
                city TEXT,
                postal_code TEXT,
                address TEXT,
                description TEXT,
                start_date TEXT,
                duration TEXT,
                vacancy_count INTEGER,
                profession TEXT,
                website TEXT,
                contact_person TEXT,
                application_url TEXT,
                application_deadline TEXT,
                requirements TEXT,
                benefits TEXT,
                salary TEXT,
                education_level TEXT,
                contract_type TEXT,
                scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Emails table (many-to-many)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS emails (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                domain TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Job-Email relationship
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS job_emails (
                job_id INTEGER,
                email_id INTEGER,
                FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
                FOREIGN KEY (email_id) REFERENCES emails(id) ON DELETE CASCADE,
                PRIMARY KEY (job_id, email_id)
            )
        ''')

        # Phone numbers table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS phones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                phone TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Job-Phone relationship
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS job_phones (
                job_id INTEGER,
                phone_id INTEGER,
                FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
                FOREIGN KEY (phone_id) REFERENCES phones(id) ON DELETE CASCADE,
                PRIMARY KEY (job_id, phone_id)
            )
        ''')

        # Application methods table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS application_methods (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                method TEXT UNIQUE NOT NULL
            )
        ''')

        # Job-Application method relationship
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS job_application_methods (
                job_id INTEGER,
                method_id INTEGER,
                FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
                FOREIGN KEY (method_id) REFERENCES application_methods(id) ON DELETE CASCADE,
                PRIMARY KEY (job_id, method_id)
            )
        ''')

        # Scrape sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS scrape_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scrape_date TIMESTAMP,
                total_jobs INTEGER,
                jobs_with_emails INTEGER,
                jobs_with_phones INTEGER,
                unique_companies INTEGER,
                json_filename TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create indexes for better query performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_jobs_company ON jobs(company_name)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_jobs_city ON jobs(city)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_jobs_postal ON jobs(postal_code)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_jobs_title ON jobs(title)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_emails_email ON emails(email)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_emails_domain ON emails(domain)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_jobs_scraped ON jobs(scraped_at)')

        conn.commit()
        conn.close()

    def import_json_file(self, json_filepath: str) -> Dict:
        """Import jobs from JSON file into database"""
        print(f"\n📥 Importing: {json_filepath}")

        with open(json_filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        jobs = data.get('jobs', [])
        stats = {
            'imported': 0,
            'updated': 0,
            'skipped': 0,
            'errors': 0
        }

        conn = self.get_connection()
        cursor = conn.cursor()

        # Create scrape session
        cursor.execute('''
            INSERT INTO scrape_sessions (scrape_date, total_jobs, jobs_with_emails,
                                        jobs_with_phones, unique_companies, json_filename)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            data.get('scrape_date'),
            data.get('total_jobs', 0),
            data.get('jobs_with_emails', 0),
            data.get('jobs_with_phones', 0),
            data.get('unique_companies', 0),
            os.path.basename(json_filepath)
        ))
        session_id = cursor.lastrowid

        for job in jobs:
            try:
                # Check if job exists
                cursor.execute('SELECT id FROM jobs WHERE url = ?', (job['url'],))
                existing = cursor.fetchone()

                if existing:
                    # Update existing job
                    job_id = existing[0]
                    self._update_job(cursor, job_id, job)
                    stats['updated'] += 1
                else:
                    # Insert new job
                    job_id = self._insert_job(cursor, job)
                    stats['imported'] += 1

                # Handle emails
                for email in job.get('emails', []):
                    self._add_email_to_job(cursor, job_id, email)

                # Handle phones
                for phone in job.get('phone_numbers', []):
                    self._add_phone_to_job(cursor, job_id, phone)

                # Handle application methods
                for method in job.get('application_methods', []):
                    self._add_application_method_to_job(cursor, job_id, method)

            except Exception as e:
                print(f"  ❌ Error importing job: {e}")
                stats['errors'] += 1
                continue

        conn.commit()
        conn.close()

        print(f"  ✅ Imported: {stats['imported']}, Updated: {stats['updated']}, Errors: {stats['errors']}")
        return stats

    def _insert_job(self, cursor, job: Dict) -> int:
        """Insert a new job"""
        cursor.execute('''
            INSERT INTO jobs (
                url, title, company_name, company_logo_url, location, city, postal_code,
                address, description, start_date, duration, vacancy_count, profession,
                website, contact_person, application_url, application_deadline,
                requirements, benefits, salary, education_level, contract_type, scraped_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            job.get('url'), job.get('title'), job.get('company_name'),
            job.get('company_logo_url'), job.get('location'), job.get('city'),
            job.get('postal_code'), job.get('address'), job.get('description'),
            job.get('start_date'), job.get('duration'), job.get('vacancy_count'),
            job.get('profession'), job.get('website'), job.get('contact_person'),
            job.get('application_url'), job.get('application_deadline'),
            job.get('requirements'), job.get('benefits'), job.get('salary'),
            job.get('education_level'), job.get('contract_type'), job.get('scraped_at')
        ))
        return cursor.lastrowid

    def _update_job(self, cursor, job_id: int, job: Dict):
        """Update an existing job"""
        cursor.execute('''
            UPDATE jobs SET
                title=?, company_name=?, company_logo_url=?, location=?, city=?,
                postal_code=?, address=?, description=?, start_date=?, duration=?,
                vacancy_count=?, profession=?, website=?, contact_person=?,
                application_url=?, application_deadline=?, requirements=?,
                benefits=?, salary=?, education_level=?, contract_type=?,
                scraped_at=?, updated_at=CURRENT_TIMESTAMP
            WHERE id=?
        ''', (
            job.get('title'), job.get('company_name'), job.get('company_logo_url'),
            job.get('location'), job.get('city'), job.get('postal_code'),
            job.get('address'), job.get('description'), job.get('start_date'),
            job.get('duration'), job.get('vacancy_count'), job.get('profession'),
            job.get('website'), job.get('contact_person'), job.get('application_url'),
            job.get('application_deadline'), job.get('requirements'), job.get('benefits'),
            job.get('salary'), job.get('education_level'), job.get('contract_type'),
            job.get('scraped_at'), job_id
        ))

    def _add_email_to_job(self, cursor, job_id: int, email: str):
        """Add email to job (with deduplication)"""
        if not email:
            return

        domain = email.split('@')[1] if '@' in email else ''

        # Insert or get email
        cursor.execute('INSERT OR IGNORE INTO emails (email, domain) VALUES (?, ?)', (email, domain))
        cursor.execute('SELECT id FROM emails WHERE email = ?', (email,))
        email_id = cursor.fetchone()[0]

        # Link to job
        cursor.execute('INSERT OR IGNORE INTO job_emails (job_id, email_id) VALUES (?, ?)', (job_id, email_id))

    def _add_phone_to_job(self, cursor, job_id: int, phone: str):
        """Add phone to job (with deduplication)"""
        if not phone:
            return

        cursor.execute('INSERT OR IGNORE INTO phones (phone) VALUES (?)', (phone,))
        cursor.execute('SELECT id FROM phones WHERE phone = ?', (phone,))
        phone_id = cursor.fetchone()[0]

        cursor.execute('INSERT OR IGNORE INTO job_phones (job_id, phone_id) VALUES (?, ?)', (job_id, phone_id))

    def _add_application_method_to_job(self, cursor, job_id: int, method: str):
        """Add application method to job"""
        if not method:
            return

        cursor.execute('INSERT OR IGNORE INTO application_methods (method) VALUES (?)', (method,))
        cursor.execute('SELECT id FROM application_methods WHERE method = ?', (method,))
        method_id = cursor.fetchone()[0]

        cursor.execute('INSERT OR IGNORE INTO job_application_methods (job_id, method_id) VALUES (?, ?)', (job_id, method_id))

    def search_jobs(self,
                   query: str = None,
                   city: str = None,
                   company: str = None,
                   has_email: bool = None,
                   has_phone: bool = None,
                   has_salary: bool = None,
                   postal_code: str = None,
                   limit: int = 100,
                   offset: int = 0) -> List[Dict]:
        """Advanced job search with filters"""

        conn = self.get_connection()
        cursor = conn.cursor()

        sql = 'SELECT DISTINCT jobs.* FROM jobs '
        joins = []
        where = []
        params = []

        # Join for email filter
        if has_email is not None:
            joins.append('LEFT JOIN job_emails ON jobs.id = job_emails.job_id')
            if has_email:
                where.append('job_emails.email_id IS NOT NULL')
            else:
                where.append('job_emails.email_id IS NULL')

        # Join for phone filter
        if has_phone is not None:
            joins.append('LEFT JOIN job_phones ON jobs.id = job_phones.job_id')
            if has_phone:
                where.append('job_phones.phone_id IS NOT NULL')
            else:
                where.append('job_phones.phone_id IS NULL')

        # Text search (title, description, company)
        if query:
            where.append('(jobs.title LIKE ? OR jobs.description LIKE ? OR jobs.company_name LIKE ?)')
            search_term = f'%{query}%'
            params.extend([search_term, search_term, search_term])

        # City filter
        if city:
            where.append('jobs.city LIKE ?')
            params.append(f'%{city}%')

        # Company filter
        if company:
            where.append('jobs.company_name LIKE ?')
            params.append(f'%{company}%')

        # Postal code filter
        if postal_code:
            where.append('jobs.postal_code LIKE ?')
            params.append(f'{postal_code}%')

        # Salary filter
        if has_salary is not None:
            if has_salary:
                where.append("jobs.salary IS NOT NULL AND jobs.salary != ''")
            else:
                where.append("(jobs.salary IS NULL OR jobs.salary = '')")

        # Build final query
        if joins:
            sql += ' '.join(joins) + ' '
        if where:
            sql += 'WHERE ' + ' AND '.join(where) + ' '

        sql += 'ORDER BY jobs.scraped_at DESC LIMIT ? OFFSET ?'
        params.extend([limit, offset])

        cursor.execute(sql, params)
        rows = cursor.fetchall()

        jobs = []
        for row in rows:
            job = dict(row)
            job['emails'] = self._get_job_emails(cursor, job['id'])
            job['phones'] = self._get_job_phones(cursor, job['id'])
            job['application_methods'] = self._get_job_application_methods(cursor, job['id'])
            jobs.append(job)

        conn.close()
        return jobs

    def _get_job_emails(self, cursor, job_id: int) -> List[str]:
        """Get all emails for a job"""
        cursor.execute('''
            SELECT e.email FROM emails e
            JOIN job_emails je ON e.id = je.email_id
            WHERE je.job_id = ?
        ''', (job_id,))
        return [row[0] for row in cursor.fetchall()]

    def _get_job_phones(self, cursor, job_id: int) -> List[str]:
        """Get all phones for a job"""
        cursor.execute('''
            SELECT p.phone FROM phones p
            JOIN job_phones jp ON p.id = jp.phone_id
            WHERE jp.job_id = ?
        ''', (job_id,))
        return [row[0] for row in cursor.fetchall()]

    def _get_job_application_methods(self, cursor, job_id: int) -> List[str]:
        """Get all application methods for a job"""
        cursor.execute('''
            SELECT am.method FROM application_methods am
            JOIN job_application_methods jam ON am.id = jam.method_id
            WHERE jam.job_id = ?
        ''', (job_id,))
        return [row[0] for row in cursor.fetchall()]

    def get_statistics(self) -> Dict:
        """Get database statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()

        stats = {}

        # Total jobs
        cursor.execute('SELECT COUNT(*) FROM jobs')
        stats['total_jobs'] = cursor.fetchone()[0]

        # Jobs with emails
        cursor.execute('SELECT COUNT(DISTINCT job_id) FROM job_emails')
        stats['jobs_with_emails'] = cursor.fetchone()[0]

        # Jobs with phones
        cursor.execute('SELECT COUNT(DISTINCT job_id) FROM job_phones')
        stats['jobs_with_phones'] = cursor.fetchone()[0]

        # Unique emails
        cursor.execute('SELECT COUNT(*) FROM emails')
        stats['unique_emails'] = cursor.fetchone()[0]

        # Unique phones
        cursor.execute('SELECT COUNT(*) FROM phones')
        stats['unique_phones'] = cursor.fetchone()[0]

        # Unique companies
        cursor.execute('SELECT COUNT(DISTINCT company_name) FROM jobs WHERE company_name IS NOT NULL AND company_name != ""')
        stats['unique_companies'] = cursor.fetchone()[0]

        # Unique cities
        cursor.execute('SELECT COUNT(DISTINCT city) FROM jobs WHERE city IS NOT NULL AND city != ""')
        stats['unique_cities'] = cursor.fetchone()[0]

        # Jobs with salary
        cursor.execute('SELECT COUNT(*) FROM jobs WHERE salary IS NOT NULL AND salary != ""')
        stats['jobs_with_salary'] = cursor.fetchone()[0]

        # Top cities
        cursor.execute('''
            SELECT city, COUNT(*) as count FROM jobs
            WHERE city IS NOT NULL AND city != "" AND city != "Stadt lädt"
            GROUP BY city ORDER BY count DESC LIMIT 10
        ''')
        stats['top_cities'] = [{'city': row[0], 'count': row[1]} for row in cursor.fetchall()]

        # Top companies
        cursor.execute('''
            SELECT company_name, COUNT(*) as count FROM jobs
            WHERE company_name IS NOT NULL AND company_name != ""
            GROUP BY company_name ORDER BY count DESC LIMIT 10
        ''')
        stats['top_companies'] = [{'company': row[0], 'count': row[1]} for row in cursor.fetchall()]

        # Email domains
        cursor.execute('''
            SELECT domain, COUNT(*) as count FROM emails
            WHERE domain IS NOT NULL AND domain != ""
            GROUP BY domain ORDER BY count DESC LIMIT 10
        ''')
        stats['top_email_domains'] = [{'domain': row[0], 'count': row[1]} for row in cursor.fetchall()]

        conn.close()
        return stats

    def get_all_emails(self) -> List[str]:
        """Get all unique emails"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT email FROM emails ORDER BY email')
        emails = [row[0] for row in cursor.fetchall()]
        conn.close()
        return emails

    def get_filter_options(self) -> Dict:
        """Get available filter options"""
        conn = self.get_connection()
        cursor = conn.cursor()

        options = {}

        # Cities
        cursor.execute('''
            SELECT DISTINCT city FROM jobs
            WHERE city IS NOT NULL AND city != "" AND city != "Stadt lädt"
            ORDER BY city
        ''')
        options['cities'] = [row[0] for row in cursor.fetchall()]

        # Companies
        cursor.execute('''
            SELECT DISTINCT company_name FROM jobs
            WHERE company_name IS NOT NULL AND company_name != ""
            ORDER BY company_name LIMIT 100
        ''')
        options['companies'] = [row[0] for row in cursor.fetchall()]

        # Postal codes (first 2 digits)
        cursor.execute('''
            SELECT DISTINCT substr(postal_code, 1, 2) as prefix FROM jobs
            WHERE postal_code IS NOT NULL AND postal_code != ""
            ORDER BY prefix
        ''')
        options['postal_prefixes'] = [row[0] for row in cursor.fetchall()]

        conn.close()
        return options


if __name__ == "__main__":
    # Test database
    db = DatabaseManager()
    print("✅ Database initialized successfully!")

    # Get statistics
    stats = db.get_statistics()
    print(f"\n📊 Database Statistics:")
    print(f"   Total jobs: {stats['total_jobs']}")
    print(f"   Jobs with emails: {stats['jobs_with_emails']}")
    print(f"   Unique emails: {stats['unique_emails']}")
    print(f"   Unique companies: {stats['unique_companies']}")
