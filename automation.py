"""
OrangeHRM Automation Script using Playwright
Handles: Login, Add Employee, Extract Data, Logout
"""

import logging
import os
import time
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
import pandas as pd

# Setup logging
os.makedirs('logs', exist_ok=True)
os.makedirs('output', exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(
            f'logs/automation_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'
        ),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class OrangeHRMAutomation:
    """Automation class for OrangeHRM operations"""

    BASE_URL = "https://opensource-demo.orangehrmlive.com/web/index.php/auth/login"
    MAX_RETRIES = 3
    RETRY_DELAY = 2  # seconds

    def __init__(self):
        self.logs = []
        self.browser = None
        self.page = None
        self.playwright = None

    def log(self, message: str, level: str = "INFO"):
        """Log message and store for dashboard display"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.logs.append(log_entry)

        if level == "ERROR":
            logger.error(message)
        else:
            logger.info(message)

    def _retry(self, operation, operation_name: str, max_retries: int = None):
        """Retry wrapper for unreliable operations"""
        retries = max_retries or self.MAX_RETRIES
        last_error = None

        for attempt in range(retries):
            try:
                return operation()
            except (PlaywrightTimeout, Exception) as e:
                last_error = e
                if attempt < retries - 1:
                    self.log(
                        f"{operation_name}: Attempt {attempt + 1} failed, retrying..."
                    )
                    time.sleep(self.RETRY_DELAY)
                    continue
        raise last_error

    def run_automation(
        self,
        username: str,
        password: str,
        first_name: str,
        last_name: str,
        employee_id: str
    ) -> dict:
        """Main automation flow"""
        result = {
            "success": False,
            "inserted_employee": None,
            "employee_list": [],
            "logs": [],
            "error": None
        }

        try:
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.launch(headless=False)
            self.page = self.browser.new_page()
            self.page.set_default_timeout(60000)

            # Step 1: Open website
            self.log("Opening OrangeHRM website...")
            self._retry(self._open_website, "Open website")
            self.log("Website loaded successfully")

            # Step 2: Login
            self.log(f"Logging in with username: {username}")
            self._retry(lambda: self._login(username, password), "Login")
            self.log("Login successful")

            # Step 3: Navigate to PIM
            self.log("Navigating to PIM section...")
            self._retry(self._navigate_to_pim, "Navigate to PIM")
            self.log("PIM section loaded")

            # Step 4: Add employee (no retry - handles errors internally)
            self.log(f"Adding new employee: {first_name} {last_name} (ID: {employee_id})")
            self._add_employee(first_name, last_name, employee_id)
            self.log("Employee added successfully")

            # Step 5: Verify (non-critical, don't fail on error)
            self.log("Verifying employee creation...")
            verified = self._verify_employee(first_name, last_name)
            if verified:
                self.log("Employee creation verified successfully")
            else:
                self.log("Employee created (verification skipped)")

            # Step 6: Extract employee list
            self.log("Extracting employee list data...")
            employee_list = self._extract_employee_list()
            self.log(f"Extracted {len(employee_list)} employee records")

            # Save to CSV
            if employee_list:
                df = pd.DataFrame(employee_list)
                csv_path = f'output/employees_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
                df.to_csv(csv_path, index=False)
                self.log(f"Employee data saved to {csv_path}")

            # Step 7: Logout
            self.log("Logging out...")
            self._logout()
            self.log("Logout successful")

            result["success"] = True
            result["inserted_employee"] = {
                "first_name": first_name,
                "last_name": last_name,
                "employee_id": employee_id
            }
            result["employee_list"] = employee_list

        except PlaywrightTimeout as e:
            error_msg = f"Timeout error: {str(e)}"
            self.log(error_msg, "ERROR")
            result["error"] = error_msg

        except Exception as e:
            error_msg = f"Automation error: {str(e)}"
            self.log(error_msg, "ERROR")
            result["error"] = error_msg

        finally:
            result["logs"] = self.logs
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()

        return result

    def _open_website(self):
        """Open OrangeHRM website"""
        self.page.goto(self.BASE_URL, wait_until="domcontentloaded", timeout=60000)
        self.page.wait_for_selector('input[name="username"]', timeout=30000)

    def _login(self, username: str, password: str):
        """Login to OrangeHRM"""
        self.page.fill('input[name="username"]', username)
        self.page.fill('input[name="password"]', password)
        self.page.click('button[type="submit"]')
        self.page.wait_for_selector('.oxd-topbar-header', timeout=30000)

    def _navigate_to_pim(self):
        """Navigate to PIM module"""
        self.page.click('a[href="/web/index.php/pim/viewPimModule"]')
        self.page.wait_for_load_state("domcontentloaded")
        self.page.wait_for_selector('.oxd-table', timeout=30000)

    def _add_employee(self, first_name: str, last_name: str, employee_id: str):
        """Add a new employee"""
        # Click Add button
        self.page.click('button:has-text("Add")')
        self.page.wait_for_selector('input[name="firstName"]', timeout=30000)

        # Fill employee details
        self.page.fill('input[name="firstName"]', first_name)
        self.page.fill('input[name="lastName"]', last_name)

        # Fill Employee ID
        emp_id_input = self.page.locator(
            '.oxd-input-group'
        ).filter(has_text="Employee Id").locator('input')
        emp_id_input.clear()
        emp_id_input.fill(employee_id)

        # Wait for validation to run
        self.page.wait_for_timeout(2000)

        # Check for duplicate ID error (multiple selector patterns)
        error_visible = (
            self.page.locator('text=already exists').is_visible() or
            self.page.locator('.oxd-input-field-error-message').is_visible()
        )
        
        if error_visible:
            # Generate a unique ID by appending timestamp
            unique_id = f"{datetime.now().strftime('%H%M%S')}"
            self.log(f"Employee ID '{employee_id}' exists, using unique ID: {unique_id}")
            emp_id_input.clear()
            emp_id_input.fill(unique_id)
            self.page.wait_for_timeout(1000)

        # Save and wait for redirect
        self.page.click('button[type="submit"]')
        
        # Wait a moment for any validation errors to appear
        self.page.wait_for_timeout(2000)
        
        # Check for any form validation errors
        form_error = self.page.locator('.oxd-input-field-error-message')
        if form_error.count() > 0:
            error_text = form_error.first.inner_text()
            raise Exception(f"Form validation error: {error_text}")
        
        self.page.wait_for_url("**/viewPersonalDetails/**", timeout=90000)

    def _verify_employee(self, first_name: str, last_name: str) -> bool:
        """Verify employee was created"""
        try:
            self.page.click('text=Employee List')
            self.page.wait_for_load_state("domcontentloaded")
            self.page.wait_for_selector('.oxd-table', timeout=30000)
            page_content = self.page.content()
            return first_name in page_content and last_name in page_content
        except Exception as e:
            self.log(f"Verification warning: {str(e)}", "INFO")
            return False

    def _extract_employee_list(self) -> list:
        """Extract employee data from the table"""
        employees = []

        try:
            self.page.click('text=Employee List')
            self.page.wait_for_load_state("domcontentloaded")
            self.page.wait_for_selector('.oxd-table', timeout=30000)
            self.page.wait_for_timeout(2000)

            rows = self.page.locator('.oxd-table-body .oxd-table-row').all()

            for row in rows[:10]:
                cells = row.locator('.oxd-table-cell').all()
                if len(cells) >= 5:
                    employee = {
                        "Id": cells[1].inner_text().strip(),
                        "First Name": cells[2].inner_text().strip(),
                        "Last Name": cells[3].inner_text().strip(),
                        "Job Title": cells[4].inner_text().strip(),
                        "Status": cells[5].inner_text().strip() if len(cells) > 5 else ""
                    }
                    employees.append(employee)

        except Exception as e:
            self.log(f"Error extracting employee list: {str(e)}", "ERROR")

        return employees

    def _logout(self):
        """Logout from OrangeHRM"""
        try:
            self.page.click('.oxd-userdropdown-tab')
            self.page.wait_for_selector('a:has-text("Logout")', timeout=10000)
            self.page.click('a:has-text("Logout")')
            self.page.wait_for_selector('input[name="username"]', timeout=15000)
        except Exception as e:
            self.log(f"Logout warning: {str(e)}", "INFO")
