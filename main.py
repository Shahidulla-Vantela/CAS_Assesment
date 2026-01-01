"""
FastAPI Backend for OrangeHRM Automation Dashboard
"""

import os
import asyncio
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from automation import OrangeHRMAutomation

# Load environment variables
load_dotenv()

app = FastAPI(title="OrangeHRM Automation Dashboard")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Thread pool for running sync Playwright code
executor = ThreadPoolExecutor(max_workers=2)


class AutomationRequest(BaseModel):
    """Request model for automation input with validation"""
    username: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=1, max_length=100)
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    employee_id: str = Field(..., min_length=1, max_length=20)


def run_sync_automation(username, password, first_name, last_name, employee_id):
    """Run automation in a separate thread"""
    automation = OrangeHRMAutomation()
    return automation.run_automation(
        username=username,
        password=password,
        first_name=first_name,
        last_name=last_name,
        employee_id=employee_id
    )


@app.get("/")
async def root():
    """Serve the dashboard HTML"""
    return FileResponse("static/index.html")


@app.get("/config")
async def get_config():
    """Return default credentials from environment"""
    return {
        "default_username": os.getenv("DEFAULT_USERNAME", ""),
        "default_password": os.getenv("DEFAULT_PASSWORD", "")
    }


@app.post("/automate")
async def run_automation(request: AutomationRequest):
    """
    Trigger automation with dashboard inputs

    - Login to OrangeHRM
    - Add new employee
    - Extract employee data
    - Logout
    """
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(
        executor,
        run_sync_automation,
        request.username,
        request.password,
        request.first_name,
        request.last_name,
        request.employee_id
    )
    return result


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
