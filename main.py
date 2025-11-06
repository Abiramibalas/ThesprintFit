import os
import sys
import uvicorn
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from logging.handlers import RotatingFileHandler

# Load environment variables
load_dotenv()
log_filename = "TheSprintfit.log"

# Detect platform
IS_WINDOWS = sys.platform == "win32"

# Fix for Unicode errors in Linux terminals
def safe_print(msg):
    try:
        print(msg)
    except UnicodeEncodeError:
        print(msg.encode("utf-8", "replace").decode("utf-8"))

# Custom Stream Handler for Windows to handle encoding
class EncodedStreamHandler(logging.StreamHandler):
    def __init__(self, stream=None):
        super().__init__(stream)
        if IS_WINDOWS:
            self.stream = open(os.dup(self.stream.fileno()), 'w', encoding='utf-8', errors='replace')

    def emit(self, record):
        try:
            msg = self.format(record)
            if IS_WINDOWS:
                self.stream.write(msg + self.terminator)
                self.stream.flush()
            else:
                safe_print(msg)  # Linux fix
        except Exception:
            self.handleError(record)

# Emoji-to-text formatter to avoid encoding issues
class EmojiToTextFormatter(logging.Formatter):
    emoji_map = {
        "✅": "[SUCCESS]",
        "❌": "[ERROR]",
        "⚠️": "[WARNING]",
        "🔥": "[AGENT]",
        "🚀": "[START]",
        "🔍": "[SEARCH]",
        "⭐": "[HIGHLIGHT]"
    }

    def format(self, record):
        if hasattr(record, 'msg'):
            for emoji, text in self.emoji_map.items():
                record.msg = str(record.msg).replace(emoji, text)
        return super().format(record)

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    force=True
)

# Create formatter with emoji replacement
formatter = EmojiToTextFormatter("%(asctime)s - %(levelname)s - %(message)s", datefmt="%Y-%m-%d %H:%M:%S")

# Remove existing handlers (prevents duplicate logs)
root_logger = logging.getLogger()
for handler in root_logger.handlers[:]:
    root_logger.removeHandler(handler)

# File handler with rotating logs (avoids oversized log files)
file_handler = RotatingFileHandler(log_filename, maxBytes=5*1024*1024, backupCount=3, encoding="utf-8")
file_handler.setFormatter(formatter)
root_logger.addHandler(file_handler)

# Console handler with encoding fix
console_handler = EncodedStreamHandler() if IS_WINDOWS else logging.StreamHandler(sys.stdout)
console_handler.setFormatter(formatter)
root_logger.addHandler(console_handler)

logger = logging.getLogger(__name__)
logger.info("[START] Logging Initialized Successfully")

# Initialize FastAPI
app = FastAPI()

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://poc.thesprintfit.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import database utilities

from database_utils import create_tables, fix_database_schema, fix_database_constraints, update_database_schema, migrate_existing_data


#Import prompt 
from prompts import (INVESTOR_PROFILE_EXTRACTION_PROMPT, PITCH_DECK_EXTRACTION_PROMPT, 
                    EXTERNAL_DATA_VALIDATION_PROMPT, THESIS_MATCHING_PROMPT,
                    SIGNAL_STRENGTH_PROMPT, INNOVATION_INDEX_PROMPT, MARKET_PULSE_PROMPT,
                    FINANCIAL_VIABILITY_PROMPT)


# Import existing routes

from existing_routes import authentication_routes, investor_routes, linkedin_routes

# Import the new agent-based routes
from fastapi_routes import (
    upload_pitch,
    compare_thesis_fit,
    get_analysis, 
    get_user_pitch_decks,
    get_thesis_fit_breakdown,
    get_pitch
)
from analysis_pipeline_patch import apply_fixes
fixed_functions = apply_fixes()

import investment_analysis

investment_analysis.get_industry_specific_system_prompt = fixed_functions["get_industry_specific_system_prompt"]
investment_analysis.create_default_validation_response_with_data = fixed_functions["create_default_validation_response_with_data"]

# Register authentication routes
app.include_router(authentication_routes)

# Register investor profile routes
app.include_router(investor_routes)

# Register LinkedIn scraping routes
app.include_router(linkedin_routes)

# Register new agent-based routes
app.post("/upload-pitch/")(upload_pitch)
app.post("/compare-thesis-fit/")(compare_thesis_fit)
app.get("/analysis/{analysis_id}")(get_analysis)
app.get("/dataroom/user-pitch-decks")(get_user_pitch_decks)
app.get("/thesis-fit-breakdown/{analysis_id}")(get_thesis_fit_breakdown)
app.get("/pitch/{investor_id}")(get_pitch) 

@app.on_event("startup")
async def startup_event():
    """Run on application startup."""
    # Create database tables if they don't exist
    create_tables()

    # Update database schema
    update_database_schema()
    
    # Fix database schema issues
    fix_database_schema()
    
    # Fix database constraints
    fix_database_constraints()

    logger.info("[SUCCESS] Application started successfully with database fixes applied")

# Main entry point
if __name__ == "__main__":
    # Run the FastAPI app
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
