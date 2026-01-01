# OrangeHRM Automation Dashboard

A dashboard-driven RPA solution for automating employee management on OrangeHRM.

## Features

- Web dashboard for entering automation inputs
- Automated login to OrangeHRM
- Add new employees via PIM module
- Handles duplicate Employee ID automatically
- Extract employee list data to CSV
- Real-time automation logs
- Success/failure status display

## Tech Stack

- **Backend:** Python 3.x, FastAPI
- **Frontend:** HTML5, CSS3, JavaScript
- **Automation:** Playwright
- **Data Export:** Pandas (CSV)

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Internet connection

## Installation & Setup

1. **Clone the repository:**
```bash
git clone https://github.com/YOUR_USERNAME/orangehrm-automation.git
cd orangehrm-automation
```

2. **Create virtual environment:**
```bash
python3 -m venv .venv
source .venv/bin/activate  # On macOS/Linux
# OR
.venv\Scripts\activate  # On Windows
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Install Playwright browser:**
```bash
playwright install chromium
```

5. **Create environment file (optional):**
```bash
echo "DEFAULT_USERNAME=Admin" > .env
echo "DEFAULT_PASSWORD=admin123" >> .env
```

## Running the Application

1. **Start the server:**
```bash
python main.py
```

2. **Open browser:**
Navigate to http://localhost:8001

3. **Run automation:**
   - Enter login credentials (Admin / admin123 for demo)
   - Enter employee details (First Name, Last Name, Employee ID)
   - Click "Run Automation"
   - Watch the browser automation execute
   - View results on the dashboard

## Project Structure

```
orangehrm-automation/
├── main.py              # FastAPI backend server
├── automation.py        # Playwright automation script
├── requirements.txt     # Python dependencies
├── .env                 # Environment variables (create manually)
├── .gitignore           # Git ignore rules
├── static/
│   ├── index.html       # Dashboard UI
│   └── style.css        # Styling
├── logs/                # Automation logs (auto-created)
└── output/              # Extracted CSV files (auto-created)
```

## Demo Credentials

- **Website:** https://opensource-demo.orangehrmlive.com
- **Username:** Admin
- **Password:** admin123

## Error Handling

- **Network timeouts:** Automatic retry (3 attempts)
- **Duplicate Employee ID:** Auto-generates unique ID
- **Form validation errors:** Displays clear error message

## Output Files

- **Logs:** `logs/automation_YYYYMMDD_HHMMSS.log`
- **CSV:** `output/employees_YYYYMMDD_HHMMSS.csv`

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Port 8001 in use | Kill process: `lsof -ti:8001 \| xargs kill -9` |
| Playwright not found | Run: `playwright install chromium` |
| Slow network timeouts | Automation has retry logic, wait for completion |
| Browser doesn't open | Ensure Chromium is installed via Playwright |

## License

MIT
