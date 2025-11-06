# Database and Utility Functions for Investment Analysis System

import fitz  # PyMuPDF
import pytesseract
import requests
import logging
import json
import io
from mistralai import Mistral
import re
import tempfile
import time
import requests
import numpy as np
import os
from PIL import Image, ImageEnhance, ImageFilter
import cv2
import psycopg2
import boto3
from psycopg2.extras import RealDictCursor
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import requests.adapters
from urllib3.util.retry import Retry
from mistralai.client import MistralClient
from dotenv import load_dotenv
import os

load_dotenv()

CONFIG = {
    'dbname': os.getenv('DB_NAME', 'abi_sprintfit'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD'),
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': os.getenv('DB_PORT', '5432')
}


logger = logging.getLogger(__name__)

# Connection pool from your original code
from psycopg2.pool import SimpleConnectionPool

MISTRAL_API_KEY = os.environ.get("MISTRAL_API_KEY")

AWS_ACCESS_KEY_ID = os.environ.get("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.environ.get("AWS_SECRET_ACCESS_KEY")
S3_BUCKET_NAME = os.environ.get("S3_BUCKET_NAME")
S3_REGION = os.environ.get("S3_REGION")
S3_BASE_URL = f"https://{S3_BUCKET_NAME}.s3.{S3_REGION}.amazonaws.com/"

# Initialize S3 client
s3_client = boto3.client(
    "s3",
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    region_name=S3_REGION
)

# Use your existing DB configuration
DB_CONFIG = {
    "host": os.getenv("DB_HOST"),  # Default to 'localhost' if not set
    "port": os.getenv("DB_PORT"),      # Default to '5432' if not set
    "database": os.getenv("DB_NAME"),  # Default to 'mydb' if not set
    "user": os.getenv("DB_USER"),    # Default to 'myuser' if not set
    "password": os.getenv("DB_PASSWORD")   # Default to empty string if not set
}
pool = SimpleConnectionPool(minconn=1, maxconn=10, **DB_CONFIG)

@contextmanager
# def get_db_connection():
#     """Database connection context manager."""
#     conn = None
#     try:
#         conn = pool.getconn()
#         yield conn
#     finally:
#         if conn:
#             pool.putconn(conn)
def get_db_connection():
    """Database connection context manager."""
    conn = None
    try:
        conn = pool.getconn()
        conn.autocommit = False  # Explicit transaction control
        yield conn
    except Exception as e:
        if conn:
            conn.rollback()
        logger.error(f"Database connection error: {str(e)}")
        raise
    finally:
        if conn:
            pool.putconn(conn)


def create_tables():
    """Create all necessary database tables for TheSprintFit application."""
    logger = logging.getLogger(__name__)
    logger.info("Initializing database with all required tables...")
    
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                # 1. Create login table for Google authentication
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS login (
                        id SERIAL PRIMARY KEY,
                        email TEXT NOT NULL,
                        linkedin_url TEXT,
                        refresh_token TEXT,
                        investor_id INTEGER,
                        investor_name TEXT,
                        investor_type TEXT,
                        background TEXT,
                        investment_experience TEXT,
                        is_active BOOLEAN DEFAULT FALSE,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        last_login TIMESTAMP
                    );
                """)
                logger.info("✅ Created login table")
                
                # 2. Create investor_profiles table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS investor_profiles (
                        investor_id SERIAL PRIMARY KEY,
                        investor_name TEXT,
                        email TEXT UNIQUE NOT NULL,
                        linkedin_url TEXT,
                        company_name TEXT,
                        investor_type TEXT,
                        investment_experience TEXT,
                        investment_focus_areas TEXT[],
                        primary_impact_areas TEXT,
                        geographical_preferences TEXT[],
                        startup_stages TEXT[],
                        business_models TEXT[],
                        target_roi FLOAT DEFAULT 0.0,
                        exit_horizon INTEGER DEFAULT 0,
                        check_size_min INTEGER DEFAULT 0,
                        check_size_max INTEGER DEFAULT 0,
                        preferred_ownership FLOAT DEFAULT 0.0,
                        revenue_milestones TEXT,
                        monthly_recurring_revenue INTEGER DEFAULT 0,
                        tam INTEGER DEFAULT 0,
                        som INTEGER DEFAULT 0,
                        sam INTEGER DEFAULT 0,
                        traction_revenue_market TEXT,
                        technology_scalability TEXT[],
                        background TEXT,
                        past_investments TEXT,
                        portfolio_count INTEGER DEFAULT 0,
                        pitch_deck_url TEXT,
                        is_profile_complete BOOLEAN DEFAULT FALSE,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP
                    );
                """)
                logger.info("✅ Created investor_profiles table")
                # **Modify the email column to allow NULL values**
                cursor.execute("""
                    ALTER TABLE investor_profiles ALTER COLUMN email DROP NOT NULL;
                """)
                logger.info("✅ Modified investor_profiles: email column can now be NULL")

                conn.commit()
                logger.info("✅ Database initialization completed successfully")

                # 3. Check if comparison_results table exists
                cursor.execute("""
                    SELECT EXISTS (
                        SELECT FROM information_schema.tables 
                        WHERE table_name = 'comparison_results'
                    );
                """)
                comparison_table_exists = cursor.fetchone()[0]
                
                if not comparison_table_exists:
                    # Create the comparison_results table with pitch_deck_id included
                    cursor.execute("""
                        CREATE TABLE comparison_results (
                            id SERIAL PRIMARY KEY,
                            investor_data JSONB NOT NULL,
                            s3_url TEXT NOT NULL,
                            startup_name TEXT DEFAULT 'Unknown Startup',
                            thesis_fit_score INTEGER,
                            investor_id INTEGER DEFAULT 0,
                            pitch_deck_id INTEGER DEFAULT NULL,
                            executive_summary JSONB,
                            detailed_analysis JSONB,
                            signal_strength JSONB,
                            innovation_index JSONB,
                            market_pulse JSONB,
                            thesis_fit JSONB,
                            strengths_and_weaknesses JSONB,
                            recommendation TEXT,
                            creation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            comparison_result JSONB,
                            market_fit_score JSONB,
                            traction_score JSONB,
                            tech_maturity_score JSONB,
                            team_strength_score JSONB,
                            financial_viability_score JSONB,
                            raw_comparison TEXT
                        );
                    """)
                    logger.info("✅ Created comparison_results table")
                else:
                    # Check if pitch_deck_id column exists in comparison_results
                    cursor.execute("""
                        SELECT EXISTS (
                            SELECT FROM information_schema.columns 
                            WHERE table_name = 'comparison_results' AND column_name = 'pitch_deck_id'
                        );
                    """)
                    column_exists = cursor.fetchone()[0]
                    
                    if not column_exists:
                        # Add pitch_deck_id column to existing comparison_results table
                        logger.info("Adding pitch_deck_id column to comparison_results table")
                        cursor.execute("""
                            ALTER TABLE comparison_results 
                            ADD COLUMN pitch_deck_id INTEGER DEFAULT NULL;
                        """)
                        logger.info("✅ Added pitch_deck_id column to comparison_results table")
                

                 # 3. Rename `id` column to `pitch_id` in pitch_decks if not already renamed
                cursor.execute("""
                    SELECT column_name FROM information_schema.columns 
                    WHERE table_name = 'pitch_decks' AND column_name = 'pitch_id';
                """)
                pitch_id_exists = cursor.fetchone()

                if not pitch_id_exists:
                    logger.info("Renaming `id` column to `pitch_id` in pitch_decks table...")
                    cursor.execute("""
                        ALTER TABLE pitch_decks RENAME COLUMN id TO pitch_id;
                    """)
                    logger.info("✅ Renamed `id` column to `pitch_id` in pitch_decks table")

                # 4. Create or modify pitch_decks table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS pitch_decks (
                        pitch_id SERIAL PRIMARY KEY,
                        s3_url TEXT NOT NULL,
                        extracted_text TEXT,
                        investor_id INTEGER DEFAULT 0,
                        upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """)
                logger.info("✅ Created/Updated pitch_decks table")
                
                
                # 5. Create data_room table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS data_room (
                        id SERIAL PRIMARY KEY,
                        comparison_id INTEGER REFERENCES comparison_results(id),
                        startup_name TEXT NOT NULL,
                        thesis_fit_score INTEGER,
                        one_liner TEXT,
                        tags TEXT[],
                        signal_strength JSONB,
                        innovation_index JSONB,
                        market_pulse JSONB,
                        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """)
                logger.info("✅ Created data_room table")
                
                # 6. Create missing_data_flags table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS missing_data_flags (
                        id SERIAL PRIMARY KEY,
                        comparison_id INTEGER REFERENCES comparison_results(id),
                        section_name TEXT NOT NULL,
                        is_missing BOOLEAN DEFAULT FALSE,
                        notes TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        CONSTRAINT missing_data_flags_comparison_id_section_name_key
                        UNIQUE (comparison_id, section_name)
                    );
                """)
                logger.info("✅ Created missing_data_flags table")
                
                # 7. Create indexes for better performance
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_comparison_results_investor_id
                    ON comparison_results(investor_id);
                    
                    CREATE INDEX IF NOT EXISTS idx_comparison_results_thesis_fit_score
                    ON comparison_results(thesis_fit_score);
                    
                    CREATE INDEX IF NOT EXISTS idx_comparison_results_creation_date
                    ON comparison_results(creation_date);
                    
                    CREATE INDEX IF NOT EXISTS idx_login_email
                    ON login(email);
                    
                    CREATE INDEX IF NOT EXISTS idx_investor_profiles_email
                    ON investor_profiles(email);
                """)
                logger.info("✅ Created basic database indexes")
                
                # 8. Create pitch_deck_id index separately
                # This is now safe because the column either existed or was added above
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_comparison_results_pitch_deck_id
                    ON comparison_results(pitch_deck_id);
                """)
                logger.info("✅ Created pitch_deck_id index")
                
                conn.commit()
                logger.info("✅ Database initialization completed successfully")
                
    except Exception as e:
        logger.error(f"❌ Error initializing database: {str(e)}", exc_info=True)
        raise

def download_pdf_from_s3(s3_url: str) -> bytes:
    """Downloads a PDF from S3 and returns its byte content."""
    try:
        logger.info(f"Downloading PDF from: {s3_url}")
        response = requests.get(s3_url)
        
        if response.status_code != 200:
            logger.error(f"Failed to download PDF from S3. Status code: {response.status_code}")
            raise Exception(f"Failed to download PDF from S3. Status code: {response.status_code}")
        
        logger.info(f"Successfully downloaded PDF ({len(response.content)} bytes)")
        return response.content
    except Exception as e:
        logger.error(f"Error downloading PDF from S3: {str(e)}", exc_info=True)
        raise

def is_image_pdf(pdf_bytes):
    """Check if a PDF is an image-based PDF by detecting empty text pages."""
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        for page in doc:
            if page.get_text().strip():
                return False
        return True
    except Exception as e:
        logger.error(f"Error checking if PDF is image-based: {str(e)}", exc_info=True)
        # If we can't determine, assume it's not an image PDF
        return False
    
def store_pdf_text_in_database(s3_url, extracted_text, investor_id=0):
    """
    Store extracted PDF text in the database.
    
    Args:
        s3_url (str): S3 URL where the PDF is stored
        extracted_text (str): Text extracted from the PDF
        investor_id (int, optional): ID of the investor
    """
    logger.info(f"Storing extracted text in database - URL: {s3_url}")
    logger.info(f"Text length: {len(extracted_text)} characters")
    # print(f"Text length: {extracted_text} characters")
    logger.info(f"Investor ID: {investor_id}")
    
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                # Check if the pitch_decks table exists
                cursor.execute("""
                    SELECT EXISTS (
                        SELECT FROM information_schema.tables 
                        WHERE table_name = 'pitch_decks'
                    );
                """)
                table_exists = cursor.fetchone()[0]
                
                if not table_exists:
                    logger.info("Creating pitch_decks table")
                    cursor.execute("""
                        CREATE TABLE pitch_decks (
                            pitch_id SERIAL PRIMARY KEY,
                            s3_url TEXT NOT NULL,
                            extracted_text TEXT,
                            investor_id INTEGER DEFAULT 0,
                            upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        );
                    """)
                else:
                    logger.info("pitch_decks table already exists")
                
                # Check if the table has the primary key column
                cursor.execute("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name = 'pitch_decks' AND column_name = 'pitch_id';
                """)
                has_primary_key = cursor.fetchone()
                
                if has_primary_key:
                    logger.info("Found primary key column: pitch_id")
                else:
                    logger.warning("No primary key found in pitch_decks table")
                
                # Store the extracted text
                logger.info("Executing database insert/update operation")
                cursor.execute("""
                
                    UPDATE pitch_decks
                        SET extracted_text = %s, upload_date = CURRENT_TIMESTAMP
                        WHERE s3_url = %s AND investor_id = %s
                        RETURNING pitch_id;

                """, ( extracted_text, s3_url, investor_id))
                
                result = cursor.fetchone()
                # IMPORTANT: Commit the transaction
                conn.commit()
                
                if result:
                    logger.info(f"✅ Database storage successful - pitch_id: {result[0]}")
                    return result[0]
                else:
                    logger.error("❌ Database storage failed - no ID returned")
                    return None
                
    except Exception as e:
        logger.error(f"❌ Error storing text in database: {str(e)}", exc_info=True)
        return None
    

def extract_text_with_mistral_ocr(pdf_bytes):
    """
    Use Mistral OCR to extract text from a PDF that contains both text and images.
    
    Args:
        pdf_bytes (bytes): PDF content as bytes
        
    Returns:
        str: Extracted text from the PDF
    """
    import requests
    import requests.adapters
    from urllib3.util.retry import Retry
    logger.info("🔹 Starting Mistral OCR extraction")
    
    try:
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = requests.adapters.HTTPAdapter(max_retries=retry_strategy)
        session = requests.Session()
        session.mount("https://", adapter)

        # Initialize Mistral client
        client = Mistral(api_key=MISTRAL_API_KEY)
        logger.info(f"API key used (first 5 chars): {MISTRAL_API_KEY[:5]}...")
        
        # Create a temporary file to save the PDF bytes
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as temp_file:
            temp_file_path = temp_file.name
            temp_file.write(pdf_bytes)
            logger.info(f"Temp file created: {temp_file_path} ({len(pdf_bytes)} bytes)")
        
        try:
            # Upload file to Mistral
            file_id = None
            try:
                logger.info("Uploading file to Mistral...")
                with open(temp_file_path, "rb") as pdf_file:
                    uploaded_pdf = client.files.upload(
                        file={
                            "file_name": f"pitch_deck_{int(time.time())}.pdf",
                            "content": pdf_file.read(),
                        },
                        purpose="ocr"
                    )
                
                file_id = uploaded_pdf.id
                logger.info(f"✅ File uploaded to Mistral successfully: {file_id}")
            except Exception as upload_error:
                logger.error(f"❌ File upload failed: {str(upload_error)}")
                return ""
            
            # Get signed URL for processing
            signed_url = None
            try:
                logger.info(f"Getting signed URL for file: {file_id}")
                signed_url = client.files.get_signed_url(file_id=file_id)
                logger.info(f"Signed URL obtained (first 30 chars): {str(signed_url.url)[:30]}...")
            except Exception as url_error:
                logger.error(f"❌ Failed to get signed URL: {str(url_error)}")
                return ""
            
            # Process the document with OCR
            try:
                logger.info("Processing document with Mistral OCR...")
                ocr_response = client.ocr.process(
                    model="mistral-ocr-latest",
                    document={
                        "type": "document_url",
                        "document_url": signed_url.url,
                    },
                    include_image_base64=False
                )
                
                # Log response type for debugging
                logger.info(f"OCR Response type: {type(ocr_response)}")
                
                # Extract text from OCR response
                extracted_text = ""
                
                # Access the pages array directly - this should contain the markdown text
                if hasattr(ocr_response, 'pages') and isinstance(ocr_response.pages, list):
                    pages = ocr_response.pages
                    logger.info(f"Found {len(pages)} pages in OCR response")
                    
                    # Extract text from each page's markdown content
                    for page in pages:
                        if hasattr(page, 'markdown') and page.markdown:
                            # Add page text to extracted text with page separator
                            page_text = page.markdown
                            
                            # Clean up the markdown - remove image references, etc.
                            page_text = re.sub(r'!\[.*?\]\(.*?\)', '', page_text)  # Remove image refs
                            page_text = re.sub(r'#{1,6}\s+', '', page_text)        # Remove headers
                            page_text = re.sub(r'\*\*|\*|__|\|', '', page_text)    # Remove markdown formatting
                            
                            extracted_text += f"\n\n--- Page {page.index + 1 if hasattr(page, 'index') else 'Unknown'} ---\n{page_text}"
                            logger.info(f"Added {len(page_text)} characters from page {page.index + 1 if hasattr(page, 'index') else 'Unknown'}")
                
                # If we couldn't extract directly, try using model_dump()
                if not extracted_text and hasattr(ocr_response, 'model_dump'):
                    try:
                        logger.info("Trying model_dump() approach")
                        dumped_data = ocr_response.model_dump()
                        
                        if 'pages' in dumped_data and isinstance(dumped_data['pages'], list):
                            logger.info(f"Found {len(dumped_data['pages'])} pages in dumped data")
                            for page in dumped_data['pages']:
                                if 'markdown' in page and page['markdown']:
                                    page_text = page['markdown']
                                    
                                    # Clean up the markdown
                                    page_text = re.sub(r'!\[.*?\]\(.*?\)', '', page_text)  # Remove image refs
                                    page_text = re.sub(r'#{1,6}\s+', '', page_text)        # Remove headers
                                    page_text = re.sub(r'\*\*|\*|__|\|', '', page_text)    # Remove markdown formatting
                                    
                                    extracted_text += f"\n\n--- Page {page.get('index', 'Unknown') + 1} ---\n{page_text}"
                    except Exception as dump_error:
                        logger.error(f"Error using model_dump(): {str(dump_error)}")
                
                # Try direct API call as a last resort if still no text
                if not extracted_text:
                    logger.info("Trying direct API call")
                    try:
                        import requests
                        headers = {
                            "Authorization": f"Bearer {MISTRAL_API_KEY}",
                            "Content-Type": "application/json"
                        }
                        
                        data = {
                            "model": "mistral-ocr-latest",
                            "document": {
                                "type": "document_url",
                                "document_url": signed_url.url
                            }
                        }
                        
                        response = requests.post(
                            "https://api.mistral.ai/v1/ocr", 
                            headers=headers,
                            json=data,
                            timeout=300
                        )
                        
                        if response.status_code == 200:
                            api_data = response.json()
                            
                            if 'pages' in api_data and isinstance(api_data['pages'], list):
                                for page in api_data['pages']:
                                    if 'markdown' in page:
                                        page_text = page['markdown']
                                        
                                        # Clean up the markdown
                                        page_text = re.sub(r'!\[.*?\]\(.*?\)', '', page_text)  # Remove image refs
                                        page_text = re.sub(r'#{1,6}\s+', '', page_text)        # Remove headers
                                        page_text = re.sub(r'\*\*|\*|__|\|', '', page_text)    # Remove markdown formatting
                                        
                                        page_num = page.get('index', 0) + 1
                                        extracted_text += f"\n\n--- Page {page_num} ---\n{page_text}"
                        else:
                            logger.error(f"Direct API call failed with status code: {response.status_code}")
                            logger.error(f"Response text: {response.text}")
                    except Exception as api_error:
                        logger.error(f"Error in direct API call: {str(api_error)}")
                
                text_length = len(extracted_text.strip())
                logger.info(f"✅ Mistral OCR extraction completed: {text_length} characters")
                
                if text_length == 0:
                    logger.warning("No text extracted from OCR response - check if the PDF contains extractable text")
                print(extracted_text)
                return extracted_text
                          
            except Exception as ocr_error:
                logger.error(f"❌ OCR processing failed: {str(ocr_error)}")
                return ""
            
        finally:
            # Clean up the temporary file
            if os.path.exists(temp_file_path):
                os.remove(temp_file_path)
                logger.info(f"Temporary file {temp_file_path} removed")
            
    except Exception as e:
        logger.error(f"❌ Error in Mistral OCR extraction: {str(e)}", exc_info=True)
        return ""

def extract_text_with_pytesseract(pdf_bytes):
    """
    Extract text from PDF using PyTesseract as a fallback.
    
    Args:
        pdf_bytes (bytes): PDF content as bytes
        
    Returns:
        str: Extracted text
    """
    logger.info("🔹 Starting PyTesseract extraction")
    
    try:
        # Load PDF using fitz (PyMuPDF)
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        all_text = ""
        
        for page_num in range(len(doc)):
            try:
                # Render page to a PIL Image
                page = doc.load_page(page_num)
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom for better OCR
                
                # Convert to PIL Image
                img = Image.open(io.BytesIO(pix.tobytes("png")))
                
                # Apply image preprocessing to enhance OCR accuracy
                img_gray = img.convert('L')
                img_gray = ImageEnhance.Contrast(img_gray).enhance(2.0)
                img_gray = img_gray.filter(ImageFilter.SHARPEN)
                
                # Use pytesseract for OCR
                page_text = pytesseract.image_to_string(img_gray, lang='eng')
                
                # Add to the overall text
                all_text += f"\n\n--- Page {page_num + 1} ---\n{page_text}"
                
                logger.info(f"Extracted {len(page_text)} characters from page {page_num + 1}")
                
            except Exception as page_error:
                logger.error(f"Error processing page {page_num}: {str(page_error)}")
        
        text_length = len(all_text.strip())
        logger.info(f"✅ PyTesseract extraction completed: {text_length} characters")
        
        return all_text
        
    except Exception as e:
        logger.error(f"❌ Error in PyTesseract extraction: {str(e)}", exc_info=True)
        return ""

def extract_text_from_pdf(pdf_bytes: bytes, s3_url: str = None, investor_id: int = 0) -> str:
    """
    Advanced extraction for hybrid pitch decks with mixed text and image content.
    Combines multiple extraction methods to get the best results.
    
    Args:
        pdf_bytes (bytes): PDF content as bytes
        s3_url (str, optional): S3 URL where the PDF is stored
        investor_id (int, optional): ID of the investor
        
    Returns:
        str: Extracted text from the PDF
    """
    logger.info(f"Starting PDF text extraction process for URL: {s3_url}")
    
    try:
        # Initialize extraction results
        extracted_texts = {
            "mistral": {"text": "", "score": 0},
            "direct": {"text": "", "score": 0},
            "tesseract": {"text": "", "score": 0}
        }
        
        # Try Mistral OCR first (best for hybrid content)
        try:
            logger.info("Attempting extraction with Mistral OCR")
            mistral_text = extract_text_with_mistral_ocr(pdf_bytes)
            
            # Score the extraction result (simple heuristic based on length and quality)
            mistral_length = len(mistral_text.strip())
            # Basic quality check - look for complete sentences and paragraphs
            mistral_quality = 1.0
            if mistral_length > 0:
                sentences = re.findall(r'[A-Z][^.!?]*[.!?]', mistral_text)
                if len(sentences) > 0:
                    mistral_quality = 1.2  # Boost quality if we have complete sentences
            
            mistral_score = mistral_length * mistral_quality
            
            extracted_texts["mistral"] = {
                "text": mistral_text,
                "score": mistral_score
            }
            
            logger.info(f"Mistral OCR extraction results: {mistral_length} characters (score: {mistral_score})")
        except Exception as mistral_error:
            logger.error(f"Mistral OCR extraction failed: {str(mistral_error)}")
        
        # Try direct extraction 
        try:
            logger.info("Attempting direct PDF text extraction")
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            direct_text = ""
            
            for page_num in range(len(doc)):
                try:
                    page = doc.load_page(page_num)
                    page_text = page.get_text("text").strip()
                    direct_text += f"\n\n--- Page {page_num + 1} ---\n{page_text}"
                except Exception as page_error:
                    logger.error(f"Error in direct extraction for page {page_num}: {str(page_error)}")
            
            # Score the direct extraction
            direct_length = len(direct_text.strip())
            direct_score = direct_length * 1.0  # Base score equals length
            
            extracted_texts["direct"] = {
                "text": direct_text,
                "score": direct_score
            }
            
            logger.info(f"Direct extraction results: {direct_length} characters (score: {direct_score})")
        except Exception as direct_error:
            logger.error(f"Direct PDF extraction failed: {str(direct_error)}")
        
        # Check if we need PyTesseract (only if other methods yielded poor results)
        best_score_so_far = max(extracted_texts["mistral"]["score"], extracted_texts["direct"]["score"])
        
        if best_score_so_far < 500:  # Threshold for considering PyTesseract
            try:
                logger.info("Attempting extraction with PyTesseract (image-based OCR)")
                tesseract_text = extract_text_with_pytesseract(pdf_bytes)
                
                # Score the tesseract extraction
                tesseract_length = len(tesseract_text.strip())
                # Tesseract is less reliable, so we weight it slightly lower
                tesseract_score = tesseract_length * 0.8
                
                extracted_texts["tesseract"] = {
                    "text": tesseract_text,
                    "score": tesseract_score
                }
                
                logger.info(f"PyTesseract extraction results: {tesseract_length} characters (score: {tesseract_score})")
            except Exception as tesseract_error:
                logger.error(f"PyTesseract extraction failed: {str(tesseract_error)}")
        
        # Determine the best extraction method
        best_method = max(extracted_texts.items(), key=lambda x: x[1]["score"])
        logger.info(f"Best extraction method: {best_method[0]} with score {best_method[1]['score']}")
        
        final_text = best_method[1]["text"]
        
        # Combine results if beneficial (e.g., direct extraction for text + OCR for image content)
        # This is an advanced option - only do this if the best method lacks content that others have
        if best_method[0] == "direct" and extracted_texts["mistral"]["score"] > 0:
            # Check if Mistral found significant content not in direct extraction
            try:
                mistral_unique = mistral_text_has_unique_content(extracted_texts["mistral"]["text"], final_text)
                if mistral_unique:
                    logger.info("Combining direct extraction with Mistral OCR for better results")
                    final_text = combine_extraction_results(final_text, extracted_texts["mistral"]["text"])
            except Exception as combine_error:
                logger.error(f"Error combining extraction results: {str(combine_error)}")
        
        # Store the text in the database if requested
        if s3_url and final_text is not None:  # Use is not None to allow empty strings
            text_length = len(final_text.strip())
            if text_length == 0:
                logger.warning(f"⚠️ Extracted text is empty for URL: {s3_url}")
                # Still store it to record the extraction attempt
            
            logger.info(f"Calling store_pdf_text_in_database with {len(final_text)} characters of text")
            # IMPROVED: Added retry mechanism for database storage
            max_retries = 3
            retry_count = 0
            storage_success = False
            
            while retry_count < max_retries and not storage_success:
                try:
                    retry_count += 1
                    if retry_count > 1:
                        logger.info(f"Retry attempt #{retry_count} for database storage")
                        time.sleep(1.0)  # Increased delay between retries
                    
                    # Attempt storage with good error handling
                    store_pdf_text_in_database(s3_url, final_text, investor_id)
                    
                    # IMPROVED: More robust verification
                    storage_success = verify_database_storage(s3_url, final_text)
                    
                    if storage_success:
                        logger.info("✅ Database storage verification successful")
                    else:
                        logger.warning("⚠️ Database verification failed, will retry direct storage")
                        
                        # IMPROVED: Direct insertion as an immediate fallback
                        direct_db_insert(s3_url, final_text, investor_id)
                        
                        # Verify the direct insertion
                        storage_success = verify_database_storage(s3_url, final_text)
                        if storage_success:
                            logger.info("✅ Direct database insertion successful")
                        else:
                            logger.error("❌ All database storage attempts failed")
                
                except Exception as storage_error:
                    logger.error(f"❌ Error during text storage (attempt {retry_count}): {str(storage_error)}", exc_info=True)
                    
                    if retry_count >= max_retries:
                        logger.error("❌ Maximum retry attempts reached, giving up on database storage")
            
            # IMPROVED: Update comparison_results table with pitch_deck_id if available
            if storage_success:
                try:
                    update_comparison_results_with_pitch_deck_id(s3_url)
                except Exception as link_error:
                    logger.error(f"❌ Error linking pitch_deck to comparison_results: {str(link_error)}")
        else:
            logger.warning(f"⚠️ Not storing text in database - s3_url: {s3_url}, text length: {len(final_text) if final_text else 0}")
        
        return final_text
    
    except Exception as e:
        logger.error(f"❌ Error in PDF text extraction: {str(e)}", exc_info=True)
        # Still try to return some text if available
        try:
            # Return the best available text, even if it's incomplete
            if "direct" in extracted_texts and extracted_texts["direct"]["text"]:
                return extracted_texts["direct"]["text"]
            elif "mistral" in extracted_texts and extracted_texts["mistral"]["text"]:
                return extracted_texts["mistral"]["text"]
            elif "tesseract" in extracted_texts and extracted_texts["tesseract"]["text"]:
                return extracted_texts["tesseract"]["text"]
        except:
            pass
        
        return ""  # Return empty string as last resort

# ADDED: New helper functions for verification and direct database operations
def verify_database_storage(s3_url, expected_text):
    """
    Verify that text was properly stored in the database.
    
    Args:
        s3_url (str): S3 URL to verify
        expected_text (str): The text we expect to find
        
    Returns:
        bool: True if verification passed, False otherwise
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                # Check if record exists
                cursor.execute("""
                    SELECT pitch_id, LENGTH(extracted_text) as text_length 
                    FROM pitch_decks 
                    WHERE s3_url = %s
                """, (s3_url,))
                verify_result = cursor.fetchone()
                
                if verify_result:
                    logger.info(f"✅ Database record found: ID {verify_result[0]} with {verify_result[1]} characters")
                    
                    # Additional verification - check if expected length matches actual length
                    expected_length = len(expected_text.strip()) if expected_text else 0
                    
                    if abs(verify_result[1] - expected_length) <= 10:  # Allow small difference due to whitespace handling
                        return True
                    else:
                        logger.warning(f"⚠️ Text length mismatch: Expected ~{expected_length}, found {verify_result[1]}")
                        
                        # Verify actual content to be sure (samples only for performance)
                        cursor.execute("""
                            SELECT LEFT(extracted_text, 100) as sample 
                            FROM pitch_decks 
                            WHERE s3_url = %s
                        """, (s3_url,))
                        sample_result = cursor.fetchone()
                        
                        if sample_result and sample_result[0]:
                            expected_sample = expected_text[:100] if expected_text else ""
                            if sample_result[0].strip() == expected_sample.strip():
                                logger.info("✅ Content sample verification passed")
                                return True
                            else:
                                logger.warning("⚠️ Content sample verification failed - text mismatch")
                                return False
                        return False
                else:
                    logger.warning(f"⚠️ No record found in pitch_decks for URL: {s3_url}")
                    return False
    except Exception as e:
        logger.error(f"❌ Error during database verification: {str(e)}")
        return False

def direct_db_insert(s3_url, extracted_text, investor_id):
    """
    Directly insert text into pitch_decks table as a fallback.
    
    Args:
        s3_url (str): S3 URL where the PDF is stored
        extracted_text (str): Text to store
        investor_id (int): Investor ID
    """
    logger.info("Attempting direct database insertion as fallback")
    
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                # Ensure table exists
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS pitch_decks (
                        pitch_id SERIAL PRIMARY KEY,
                        s3_url TEXT NOT NULL,
                        extracted_text TEXT,
                        investor_id INTEGER DEFAULT 0,
                        upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """)
                
                # Check if record exists
                cursor.execute("""
                    SELECT pitch_id FROM pitch_decks 
                    WHERE s3_url = %s AND investor_id = %s
                """, (s3_url, investor_id))
                
                existing_record = cursor.fetchone()
                
                if existing_record:
                    # Update existing record
                    cursor.execute("""
                        UPDATE pitch_decks 
                        SET extracted_text = %s, upload_date = CURRENT_TIMESTAMP
                        WHERE s3_url = %s AND investor_id = %s
                        RETURNING pitch_id;
                    """, (extracted_text, s3_url, investor_id))
                else:
                    # Insert new record
                    cursor.execute("""
                        INSERT INTO pitch_decks (s3_url, extracted_text, investor_id, upload_date)
                        VALUES (%s, %s, %s, CURRENT_TIMESTAMP)
                        RETURNING pitch_id;
                    """, (s3_url, extracted_text, investor_id))
                
                result = cursor.fetchone()
                conn.commit()
                
                if result:
                    logger.info(f"✅ Direct insertion successful - pitch_id: {result[0]}")
                    return result[0]
                else:
                    logger.error("❌ Direct insertion failed - no ID returned")
                    return None
    except Exception as e:
        logger.error(f"❌ Error during direct DB insertion: {str(e)}")
        return None


def store_pdf_text_in_database(s3_url, extracted_text, investor_id=0):
    """
    Store extracted PDF text in the database.
    
    Args:
        s3_url (str): S3 URL where the PDF is stored
        extracted_text (str): Text extracted from the PDF
        investor_id (int, optional): ID of the investor
    """
    logger.info(f"Storing extracted text in database - URL: {s3_url}")
    logger.info(f"Text length: {len(extracted_text)} characters")
    # print(f"Text length: {extracted_text} characters")
    logger.info(f"Investor ID: {investor_id}")
    
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                # Check if the pitch_decks table exists
                cursor.execute("""
                    SELECT EXISTS (
                        SELECT FROM information_schema.tables 
                        WHERE table_name = 'pitch_decks'
                    );
                """)
                table_exists = cursor.fetchone()[0]
                
                if not table_exists:
                    logger.info("Creating pitch_decks table")
                    cursor.execute("""
                        CREATE TABLE pitch_decks (
                            pitch_id SERIAL PRIMARY KEY,
                            s3_url TEXT NOT NULL,
                            extracted_text TEXT,
                            investor_id INTEGER DEFAULT 0,
                            upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        );
                    """)
                else:
                    logger.info("pitch_decks table already exists")
                
                # Check if the record already exists
                cursor.execute("""
                    SELECT pitch_id FROM pitch_decks 
                    WHERE s3_url = %s AND investor_id = %s
                """, (s3_url, investor_id))
                
                existing_record = cursor.fetchone()
                
                if existing_record:
                    # Update existing record
                    logger.info(f"Updating existing record with pitch_id: {existing_record[0]}")
                    cursor.execute("""
                        UPDATE pitch_decks
                        SET extracted_text = %s, upload_date = CURRENT_TIMESTAMP
                        WHERE s3_url = %s AND investor_id = %s
                        RETURNING pitch_id;
                    """, (extracted_text, s3_url, investor_id))
                else:
                    # Insert new record
                    logger.info("Creating new record")
                    cursor.execute("""
                        INSERT INTO pitch_decks (s3_url, extracted_text, investor_id, upload_date)
                        VALUES (%s, %s, %s, CURRENT_TIMESTAMP)
                        RETURNING pitch_id;
                    """, (s3_url, extracted_text, investor_id))
                
                result = cursor.fetchone()
                # IMPORTANT: Commit the transaction
                conn.commit()
                
                if result:
                    logger.info(f"✅ Database storage successful - pitch_id: {result[0]}")
                    return result[0]
                else:
                    logger.error("❌ Database storage failed - no ID returned")
                    return None
                
    except Exception as e:
        logger.error(f"❌ Error storing text in database: {str(e)}", exc_info=True)
        return None

def update_comparison_results_with_pitch_deck_id(s3_url):
    """
    Update comparison_results table with pitch_deck_id reference.
    
    Args:
        s3_url (str): S3 URL to link records
    """
    logger.info(f"Linking pitch_deck with comparison_results for URL: {s3_url}")
    
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                # First get pitch_id
                cursor.execute("""
                    SELECT pitch_id FROM pitch_decks WHERE s3_url = %s
                """, (s3_url,))
                
                pitch_result = cursor.fetchone()
                
                if pitch_result:
                    pitch_id = pitch_result[0]
                    logger.info(f"Found pitch_id {pitch_id} for URL: {s3_url}")
                    
                    # Update any comparison_results records with matching s3_url
                    cursor.execute("""
                        UPDATE comparison_results
                        SET pitch_deck_id = %s
                        WHERE s3_url = %s AND (pitch_deck_id IS NULL OR pitch_deck_id = 0)
                        RETURNING id
                    """, (pitch_id, s3_url))
                    
                    update_results = cursor.fetchall()
                    conn.commit()
                    
                    if update_results:
                        logger.info(f"✅ Updated {len(update_results)} comparison_results records with pitch_deck_id {pitch_id}")
                        return True
                    else:
                        logger.warning(f"No comparison_results records found or updated for URL: {s3_url}")
                        return False
                else:
                    logger.warning(f"No pitch_deck record found for URL: {s3_url}")
                    return False
    except Exception as e:
        logger.error(f"❌ Error updating comparison_results references: {str(e)}")
        return False
def mistral_text_has_unique_content(mistral_text, direct_text):
    """
    Check if Mistral OCR has found significant content not in direct extraction.
    
    Args:
        mistral_text (str): Text extracted via Mistral OCR
        direct_text (str): Text extracted via direct PyMuPDF extraction
        
    Returns:
        bool: True if Mistral has significant unique content
    """
    # Simple heuristic: If Mistral has at least 30% more content, it likely has unique parts
    if len(mistral_text.strip()) > len(direct_text.strip()) * 1.3:
        return True
    
    # More advanced check: Look for complete sentences in Mistral that aren't in direct text
    mistral_sentences = re.findall(r'[A-Z][^.!?]*[.!?]', mistral_text)
    unique_sentences = 0
    
    for sentence in mistral_sentences:
        if sentence.strip() and sentence.strip() not in direct_text:
            unique_sentences += 1
    
    # If Mistral has several unique sentences, it's worth combining
    return unique_sentences >= 3
def combine_extraction_results(primary_text, secondary_text):
    """
    Intelligently combine results from different extraction methods.
    
    Args:
        primary_text (str): Text from the primary extraction method
        secondary_text (str): Text from the secondary extraction method
        
    Returns:
        str: Combined text
    """
    combined_text = primary_text
    
    # Split texts into pages
    primary_pages = re.split(r'---\s+Page\s+\d+\s+---', primary_text)
    secondary_pages = re.split(r'---\s+Page\s+\d+\s+---', secondary_text)
    
    # Extract page numbers
    primary_page_numbers = re.findall(r'---\s+Page\s+(\d+)\s+---', primary_text)
    secondary_page_numbers = re.findall(r'---\s+Page\s+(\d+)\s+---', secondary_text)
    
    # For pages where secondary text has significantly more content, append it
    for i, (p_num, s_num) in enumerate(zip(primary_page_numbers, secondary_page_numbers)):
        if int(p_num) == int(s_num) and i+1 < len(primary_pages) and i+1 < len(secondary_pages):
            p_content = primary_pages[i+1]
            s_content = secondary_pages[i+1]
            
            # If secondary has significantly more content for this page
            if len(s_content.strip()) > len(p_content.strip()) * 1.5:
                # Replace this page in the combined text
                combined_text = combined_text.replace(
                    f"--- Page {p_num} ---{p_content}",
                    f"--- Page {p_num} ---{s_content}"
                )
    
    return combined_text

def process_page(doc, page_num, ocr_config):

    """Process individual page using multi-layered extraction approach."""
    page = doc.load_page(page_num)
    result = {"content": "", "method": ""}
    
    # Step 1: Try direct text extraction first
    direct_text = page.get_text("text").strip()
    
    # Step 2: Detect if the page has significant text content
    # More sophisticated than just checking length - analyze text blocks
    text_blocks = page.get_text("blocks")
    has_sufficient_text = len(direct_text) > 100 and len(text_blocks) > 2
    
    # Step 3: Check if the page contains images
    has_images = len(page.get_images(full=True)) > 0
    
    # Step 4: Decision tree for extraction method
    if has_sufficient_text and not has_images:
        # Case: Text-only page - use direct extraction
        result["content"] = direct_text
        result["method"] = "direct_extraction"
    elif has_sufficient_text and has_images:
        # Case: Hybrid page - combine extraction methods
        result["content"] = direct_text + "\n" + extract_text_from_images(page, ocr_config)
        result["method"] = "hybrid"
    else:
        # Case: Mostly images or complex layout - use full page OCR
        result["content"] = perform_full_page_ocr(page, ocr_config)
        result["method"] = "full_ocr"
    
    return result
def extract_text_from_images(page, ocr_config):
    """Extract text specifically from image regions on a page."""
    text_from_images = ""
    
    # Get images from the page
    img_list = page.get_images(full=True)
    
    for img_index, img_info in enumerate(img_list):
        try:
            # Get the image data
            xref = img_info[0]
            base_image = page.parent.extract_image(xref)
            image_bytes = base_image["image"]
            
            # Convert to PIL Image
            img = Image.open(io.BytesIO(image_bytes))
            
            # Process the image for better OCR results using adaptive techniques
            enhanced_img = enhance_image_for_ocr(img)
            
            # Perform OCR with optimal settings for images in pitch decks
            ocr_text = pytesseract.image_to_string(
                enhanced_img,
                config=f'--psm {ocr_config["psm_mode"]} --oem {ocr_config["engine_mode"]}',
                lang=ocr_config["lang"]
            )
            
            if ocr_text.strip():
                text_from_images += f"\n{ocr_text.strip()}\n"
                
        except Exception as e:
            logger.error(f"Error extracting text from image: {str(e)}")
    
    return text_from_images

def perform_full_page_ocr(page, ocr_config):
    """Perform OCR on the entire page with advanced preprocessing."""
    # Render page at higher resolution for better OCR
    zoom = ocr_config["scale_factor"]
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    
    # Convert to PIL Image
    img = Image.open(io.BytesIO(pix.tobytes("png")))
    
    # Apply advanced image preprocessing
    enhanced_img = enhance_image_for_ocr(img, advanced=True)
    
    # Try multiple OCR approaches and combine results
    combined_text = ""
    
    # Approach 1: Standard OCR with automatic page segmentation
    text1 = pytesseract.image_to_string(
        enhanced_img, 
        config=f'--psm 3 --oem 2',
        lang='eng'
    )
    
    # Approach 2: OCR optimized for reading tables
    text2 = pytesseract.image_to_string(
        enhanced_img, 
        config=f'--psm 6 --oem 2',
        lang='eng'
    )
    
    # Choose the result with more content
    if len(text1) > len(text2):
        combined_text = text1
    else:
        combined_text = text2
        
    # Additional check - if OCR failed to extract meaningful text, try with different settings
    if len(combined_text.strip()) < 50:
        # Last attempt with aggressive preprocessing
        aggressive_img = enhance_image_for_ocr(img, advanced=True, aggressive=True)
        text3 = pytesseract.image_to_string(
            aggressive_img, 
            config=f'--psm 1 --oem 2',
            lang='eng'
        )
        if len(text3.strip()) > len(combined_text.strip()):
            combined_text = text3
    
    return combined_text.strip()
def enhance_image_for_ocr(img, advanced=False, aggressive=False):
    """
    Enhance image for better OCR with adaptive techniques based on image characteristics.
    
    Args:
        img: PIL Image
        advanced: Whether to use advanced preprocessing
        aggressive: Whether to use aggressive preprocessing for difficult cases
        
    Returns:
        PIL Image: Enhanced image
    """
    # First, ensure we're working with RGB or grayscale
    if img.mode == 'RGBA':
        img = img.convert('RGB')
    
    # Convert to grayscale
    img_gray = img.convert('L')
    
    if not advanced:
        # Simple enhancement for standard images
        enhancer = ImageEnhance.Contrast(img_gray)
        img_contrast = enhancer.enhance(2.0)
        return img_contrast
    
    # Advanced enhancement for complex images
    # Convert to numpy array for OpenCV processing
    np_img = np.array(img_gray)
    
    # Adaptive thresholding instead of global threshold
    if aggressive:
        # More aggressive preprocessing for difficult images
        # Perform CLAHE (Contrast Limited Adaptive Histogram Equalization)
        clahe = cv2.createCLAHE(clipLimit=5.0, tileGridSize=(8, 8))
        np_img = clahe.apply(np_img)
        
        # Apply bilateral filter to preserve edges while reducing noise
        np_img = cv2.bilateralFilter(np_img, 9, 75, 75)
        
        # Apply adaptive threshold
        np_img = cv2.adaptiveThreshold(
            np_img, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
        )
    else:
        # Standard advanced preprocessing
        # Apply Gaussian blur to reduce noise
        np_img = cv2.GaussianBlur(np_img, (3, 3), 0)
        
        # Apply Otsu's thresholding
        _, np_img = cv2.threshold(np_img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # Convert back to PIL Image
    enhanced_img = Image.fromarray(np_img)
    
    # Additional sharpening for clarity
    enhanced_img = enhanced_img.filter(ImageFilter.SHARPEN)
    
    return enhanced_img

def fix_database_schema():
    """
    Update the database schema to fix the NOT NULL constraint issue and ensure compatibility
    with the new analysis system.
    """
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            # First, check if the comparison_results table exists
            cursor.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = 'comparison_results'
                );
            """)
            table_exists = cursor.fetchone()[0]
            
            if table_exists:
                # Check if investor_id column exists
                cursor.execute("""
                    SELECT EXISTS (
                        SELECT FROM information_schema.columns 
                        WHERE table_name = 'comparison_results' AND column_name = 'investor_id'
                    );
                """)
                investor_id_exists = cursor.fetchone()[0]
                
                if not investor_id_exists:
                    # Add investor_id column
                    cursor.execute("""
                        ALTER TABLE comparison_results 
                        ADD COLUMN investor_id INTEGER NOT NULL DEFAULT 0;
                    """)
                    
                    # Create an index for faster lookups
                    cursor.execute("""
                        CREATE INDEX IF NOT EXISTS idx_comparison_results_investor_id 
                        ON comparison_results(investor_id);
                    """)
                    
                    logger.info("✅ Added investor_id column to comparison_results table")
                
                # Alter the comparison_results table to allow NULL for comparison_result temporarily
                # This is a safer approach than dropping the table
                cursor.execute("""
                    ALTER TABLE comparison_results 
                    ALTER COLUMN comparison_result DROP NOT NULL;
                """)
                
                # Add any missing columns that are needed for the new system
                # First check if columns exist
                cursor.execute("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name = 'comparison_results';
                """)
                existing_columns = [col[0] for col in cursor.fetchall()]
                
                # Add missing columns if they don't exist
                if 'startup_name' not in existing_columns:
                    cursor.execute("""
                        ALTER TABLE comparison_results 
                        ADD COLUMN startup_name TEXT DEFAULT 'Unknown Startup';
                    """)
                
                if 'thesis_fit_score' not in existing_columns:
                    cursor.execute("""
                        ALTER TABLE comparison_results 
                        ADD COLUMN thesis_fit_score INTEGER;
                    """)
                
                if 'executive_summary' not in existing_columns:
                    cursor.execute("""
                        ALTER TABLE comparison_results 
                        ADD COLUMN executive_summary JSONB;
                    """)
                
                if 'detailed_analysis' not in existing_columns:
                    cursor.execute("""
                        ALTER TABLE comparison_results 
                        ADD COLUMN detailed_analysis JSONB;
                    """)
                
                if 'created_at' not in existing_columns:
                    cursor.execute("""
                        ALTER TABLE comparison_results 
                        ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP;
                    """)
                
                # Add component score columns
                for component in ['market_fit_score', 'traction_score', 'tech_maturity_score', 
                                'team_strength_score', 'financial_viability_score']:
                    if component not in existing_columns:
                        cursor.execute(f"""
                            ALTER TABLE comparison_results 
                            ADD COLUMN {component} JSONB;
                        """)
            else:
                # Create the table if it doesn't exist
                cursor.execute("""
                    CREATE TABLE comparison_results (
                        id SERIAL PRIMARY KEY,
                        investor_data JSONB NOT NULL,
                        s3_url TEXT NOT NULL,
                        startup_name TEXT NOT NULL DEFAULT 'Unknown Startup',
                        thesis_fit_score INTEGER,
                        investor_id INTEGER NOT NULL DEFAULT 0,
                        executive_summary JSONB,
                        detailed_analysis JSONB,
                        signal_strength JSONB,
                        innovation_index JSONB,
                        market_pulse JSONB,
                        thesis_fit JSONB,
                        strengths_and_weaknesses JSONB,
                        recommendation TEXT,
                        creation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        
                        -- Legacy fields for backward compatibility
                        comparison_result JSONB,
                        market_fit_score JSONB,
                        traction_score JSONB,
                        tech_maturity_score JSONB,
                        team_strength_score JSONB,
                        financial_viability_score JSONB,
                        raw_comparison TEXT
                    );
                """)
                
                # Create an index for faster lookups
                cursor.execute("""
                    CREATE INDEX idx_comparison_results_investor_id 
                    ON comparison_results(investor_id);
                """)
            
            # Commit the changes
            conn.commit()
            print("✅ Database schema updated successfully")

def inspect_table_columns(table_name):
    """Get all column names for a given table."""
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name = %s;
            """, (table_name,))
            columns = [row[0] for row in cursor.fetchall()]
            logger.info(f"Columns in {table_name}: {columns}")
            return columns

def fix_database_constraints():
    """
    Add missing constraints to database tables to support ON CONFLICT operations.
    """
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            # First check if the missing_data_flags table exists
            cursor.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = 'missing_data_flags'
                );
            """)
            missing_data_flags_exists = cursor.fetchone()[0]
            
            if missing_data_flags_exists:
                # Check if the constraint already exists
                cursor.execute("""
                    SELECT COUNT(*)
                    FROM pg_constraint
                    WHERE conname = 'missing_data_flags_comparison_id_section_name_key';
                """)
                constraint_exists = cursor.fetchone()[0] > 0
                
                if not constraint_exists:
                    # Add composite unique constraint for ON CONFLICT support
                    try:
                        cursor.execute("""
                            ALTER TABLE missing_data_flags
                            ADD CONSTRAINT missing_data_flags_comparison_id_section_name_key
                            UNIQUE (comparison_id, section_name);
                        """)
                        logger.info("✅ Added unique constraint to missing_data_flags table")
                    except Exception as e:
                        logger.error(f"❌ Error adding constraint to missing_data_flags: {str(e)}")
            
            # Check if the data_room table exists
            cursor.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = 'data_room'
                );
            """)
            data_room_exists = cursor.fetchone()[0]
            
            if data_room_exists:
                # Check if the constraint already exists
                cursor.execute("""
                    SELECT COUNT(*)
                    FROM pg_constraint
                    WHERE conname = 'data_room_comparison_id_key';
                """)
                constraint_exists = cursor.fetchone()[0] > 0
                
                if not constraint_exists:
                    # Add unique constraint for comparison_id
                    try:
                        cursor.execute("""
                            ALTER TABLE data_room
                            ADD CONSTRAINT data_room_comparison_id_key
                            UNIQUE (comparison_id);
                        """)
                        logger.info("✅ Added unique constraint to data_room table")
                    except Exception as e:
                        logger.error(f"❌ Error adding constraint to data_room: {str(e)}")
            
            # Commit the changes
            conn.commit()
            logger.info("✅ Database constraints fixed successfully")

def store_analysis_result(comparison_id, analysis_result):
    """Store the analysis result in the database."""
    try:
        # Handle the case where startup_name might be missing
        if "startup_name" not in analysis_result:
            analysis_result["startup_name"] = "Unknown Startup"
            
        # Ensure startup_name is a simple string, not a dictionary or JSON
        startup_name = analysis_result.get("startup_name")
        if isinstance(startup_name, dict):
            # If it's a dictionary, extract a meaningful value or use default
            if "name" in startup_name:
                startup_name = startup_name["name"]
            else:
                startup_name = next(iter(startup_name.values()), "Unknown Startup")

        # Get table columns first
        columns = inspect_table_columns('comparison_results')
        
        # Create a dict of updates
        updates = {}
        
        # Add fields if they exist in the schema
        if 'comparison_result' in columns:
            if isinstance(analysis_result, dict):
                updates['comparison_result'] = json.dumps(analysis_result)
            else:
                updates['comparison_result'] = str(analysis_result)
        if 'executive_summary' in columns:
            exec_summary = analysis_result.get("executive_summary", {})
            if isinstance(exec_summary, dict):
                updates['executive_summary'] = json.dumps(exec_summary)
            else:
                updates['executive_summary'] = json.dumps({"full_text": exec_summary})
        if 'detailed_analysis' in columns:
            detailed = analysis_result.get("detailed_analysis", {})
            if isinstance(detailed, dict):
                updates['detailed_analysis'] = json.dumps(detailed)
            else:
                updates['detailed_analysis'] = json.dumps({"analysis": str(detailed)})
        if 'market_fit_score' in columns:
            market_fit = analysis_result.get("detailed_analysis", {}).get("Market Fit", {})
            if isinstance(market_fit, dict):
                updates['market_fit_score'] = json.dumps(market_fit)
            else:
                updates['market_fit_score'] = json.dumps({"score": 50, "analysis": str(market_fit)})
        if 'traction_score' in columns:
            traction = analysis_result.get("detailed_analysis", {}).get("Traction", {})
            if isinstance(traction, dict):
                updates['traction_score'] = json.dumps(traction)
            else:
                updates['traction_score'] = json.dumps({"score": 50, "analysis": str(traction)})
        if 'tech_maturity_score' in columns:
            tech = analysis_result.get("detailed_analysis", {}).get("Tech & Product Maturity", {})
            if isinstance(tech, dict):
                updates['tech_maturity_score'] = json.dumps(tech)
            else:
                updates['tech_maturity_score'] = json.dumps({"score": 50, "analysis": str(tech)})
        if 'team_strength_score' in columns:
            team = analysis_result.get("detailed_analysis", {}).get("Team Strength", {})
            if isinstance(team, dict):
                updates['team_strength_score'] = json.dumps(team)
            else:
                updates['team_strength_score'] = json.dumps({"score": 50, "analysis": str(team)})
        if 'financial_viability_score' in columns:
            financial = analysis_result.get("detailed_analysis", {}).get("Financial Viability", {})
            if isinstance(financial, dict):
                updates['financial_viability_score'] = json.dumps(financial)
            else:
                updates['financial_viability_score'] = json.dumps({"score": 50, "analysis": str(financial)})
        if 'thesis_fit_score' in columns:
            if "thesis_fit_score" in analysis_result:
                updates['thesis_fit_score'] = analysis_result.get("thesis_fit_score", 0)
            else:
                updates['thesis_fit_score'] = 50
        if 'startup_name' in columns:
            updates['startup_name'] = startup_name
            
        # Create the SQL query parts
        set_parts = [f"{col} = %s" for col in updates.keys()]
        set_sql = ", ".join(set_parts)
        values = list(updates.values())
        values.append(comparison_id)  # For the WHERE clause
        
        # Determine the primary key column
        pk_column = None
        for possible_pk in ['id', 'comparison_id', 'comparison_results_id']:
            if possible_pk in columns:
                pk_column = possible_pk
                break
                
        if not pk_column:
            logger.error("❌ Could not identify primary key column in comparison_results table")
            return False
        
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                # Update the comparison result
                update_query = f"""
                    UPDATE comparison_results
                    SET {set_sql}
                    WHERE {pk_column} = %s
                """
                
                logger.info(f"Executing UPDATE: {update_query}")
                cursor.execute(update_query, values)
                
                # Only proceed with missing_data_flags if that table exists
                cursor.execute("""
                    SELECT EXISTS (
                        SELECT FROM information_schema.tables 
                        WHERE table_name = 'missing_data_flags'
                    );
                """)
                missing_data_flags_exists = cursor.fetchone()[0]
                
                if missing_data_flags_exists:
                    # Store missing data flags
                    missing_flags = analysis_result.get("missing_data_flags", {})
                    if isinstance(missing_flags, dict):
                        for section, is_missing in missing_flags.items():
                            cursor.execute("""
                                INSERT INTO missing_data_flags
                                (comparison_id, section_name, is_missing)
                                VALUES (%s, %s, %s)
                                ON CONFLICT (comparison_id, section_name) 
                                DO UPDATE SET is_missing = EXCLUDED.is_missing
                            """, (
                                comparison_id,
                                section,
                                is_missing
                            ))
                
                # Only proceed with data_room if that table exists
                cursor.execute("""
                    SELECT EXISTS (
                        SELECT FROM information_schema.tables 
                        WHERE table_name = 'data_room'
                    );
                """)
                data_room_exists = cursor.fetchone()[0]
                
                if data_room_exists:
                    # Get data_room columns
                    data_room_cols = inspect_table_columns('data_room')
                    
                    # Only proceed if we have the necessary columns
                    if 'startup_name' in data_room_cols and 'comparison_id' in data_room_cols:
                        # Check if a record already exists
                        cursor.execute("""
                            SELECT id FROM data_room WHERE comparison_id = %s
                        """, (comparison_id,))
                        
                        existing_record = cursor.fetchone()

                        one_liner = ""
                        exec_summary = analysis_result.get("executive_summary", {})
                        if isinstance(exec_summary, dict) and "Executive Summary" in exec_summary:
                            one_liner = str(exec_summary["Executive Summary"])[:100] + "..."
                        elif isinstance(exec_summary, str):
                            one_liner = exec_summary[:100] + "..."
                        else:
                            one_liner = f"Analysis summary for {startup_name}"
                        
                        # Get thesis fit score safely
                        thesis_score = 50
                        if isinstance(analysis_result.get("thesis_fit_score"), (int, float)):
                            thesis_score = analysis_result["thesis_fit_score"]
                        
                        if existing_record:
                            # Update existing record
                            cursor.execute("""
                                UPDATE data_room
                                SET startup_name = %s,
                                    thesis_fit_score = %s,
                                    one_liner = %s,
                                    last_updated = CURRENT_TIMESTAMP
                                WHERE comparison_id = %s
                            """, (
                                startup_name,
                                thesis_score,
                                one_liner,
                                comparison_id
                            ))
                        else:
                            # Insert new record
                            cursor.execute("""
                                INSERT INTO data_room
                                (comparison_id, startup_name, thesis_fit_score, one_liner)
                                VALUES (%s, %s, %s, %s)
                            """, (
                                comparison_id,
                                startup_name,
                                thesis_score,
                                one_liner
                            ))
                
                conn.commit()
                logger.info(f"✅ Analysis result stored for comparison ID: {comparison_id}")
                return True
    except Exception as e:
        logger.error(f"❌ Error storing analysis result: {str(e)}", exc_info=True)
        return False

def update_database_schema():
    """
    Updates the database schema to support the enhanced investment analysis system.
    This adds new columns to store the structured data from the 4-agent architecture.
    """
    
    logger = logging.getLogger(__name__)
    logger.info("Starting database schema update for enhanced investment analysis...")
    
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                # First check if the comparison_results table exists
                cursor.execute("""
                    SELECT EXISTS (
                        SELECT FROM information_schema.tables 
                        WHERE table_name = 'comparison_results'
                    );
                """)
                
                table_exists = cursor.fetchone()[0]
                
                if not table_exists:
                    # Create the table with all the enhanced fields
                    cursor.execute("""
                        CREATE TABLE comparison_results (
                            id SERIAL PRIMARY KEY,
                            investor_data JSONB NOT NULL,
                            s3_url TEXT NOT NULL,
                            startup_name TEXT NOT NULL DEFAULT 'Unknown Startup',
                            thesis_fit_score INTEGER,
                            investor_id INTEGER NOT NULL DEFAULT 0,
                            executive_summary JSONB,
                            detailed_analysis JSONB,
                            signal_strength JSONB,
                            innovation_index JSONB,
                            market_pulse JSONB,
                            thesis_fit JSONB,
                            strengths_and_weaknesses JSONB,
                            recommendation TEXT,
                            creation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            
                            -- Legacy fields for backward compatibility
                            comparison_result JSONB,
                            market_fit_score JSONB,
                            traction_score JSONB,
                            tech_maturity_score JSONB,
                            team_strength_score JSONB,
                            financial_viability_score JSONB,
                            raw_comparison TEXT
                        );
                    """)
                    
                    logger.info("✅ Created comparison_results table with enhanced fields")
                else:
                    # Table exists, check if we need to add the new columns
                    # Get existing columns
                    cursor.execute("""
                        SELECT column_name
                        FROM information_schema.columns
                        WHERE table_name = 'comparison_results';
                    """)
                    
                    existing_columns = [row[0] for row in cursor.fetchall()]
                    
                    # Add new columns if they don't exist
                    columns_to_add = {
                        "executive_summary": "JSONB",
                        "detailed_analysis": "JSONB",
                        "signal_strength": "JSONB",
                        "innovation_index": "JSONB", 
                        "market_pulse": "JSONB",
                        "thesis_fit": "JSONB",
                        "strengths_and_weaknesses": "JSONB",
                        "recommendation": "TEXT",
                        "creation_date": "TIMESTAMP DEFAULT CURRENT_TIMESTAMP",
                        "pitch_deck_id": "INTEGER DEFAULT NULL"
                    }
                    
                    for column, data_type in columns_to_add.items():
                        if column not in existing_columns:
                            cursor.execute(f"""
                                ALTER TABLE comparison_results
                                ADD COLUMN {column} {data_type};
                            """)
                            logger.info(f"✅ Added column {column} ({data_type}) to comparison_results table")
                
                # Create indexes for better performance
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_comparison_results_investor_id
                    ON comparison_results(investor_id);
                               
                    CREATE INDEX IF NOT EXISTS idx_comparison_results_pitch_deck_id
                    ON comparison_results(pitch_deck_id);
                    
                    CREATE INDEX IF NOT EXISTS idx_comparison_results_thesis_fit_score
                    ON comparison_results(thesis_fit_score);
                    
                    CREATE INDEX IF NOT EXISTS idx_comparison_results_creation_date
                    ON comparison_results(creation_date);
                """)
                
                # Check if data_room table exists and update it if needed
                cursor.execute("""
                    SELECT EXISTS (
                        SELECT FROM information_schema.tables 
                        WHERE table_name = 'data_room'
                    );
                """)
                
                data_room_exists = cursor.fetchone()[0]
                
                if data_room_exists:
                    # Get existing columns
                    cursor.execute("""
                        SELECT column_name
                        FROM information_schema.columns
                        WHERE table_name = 'data_room';
                    """)
                    
                    existing_columns = [row[0] for row in cursor.fetchall()]
                    
                    # Add new columns if they don't exist
                    if "signal_strength" not in existing_columns:
                        cursor.execute("""
                            ALTER TABLE data_room
                            ADD COLUMN signal_strength JSONB;
                        """)
                        logger.info("✅ Added signal_strength column to data_room table")
                    
                    if "innovation_index" not in existing_columns:
                        cursor.execute("""
                            ALTER TABLE data_room
                            ADD COLUMN innovation_index JSONB;
                        """)
                        logger.info("✅ Added innovation_index column to data_room table")
                    
                    if "market_pulse" not in existing_columns:
                        cursor.execute("""
                            ALTER TABLE data_room
                            ADD COLUMN market_pulse JSONB;
                        """)
                        logger.info("✅ Added market_pulse column to data_room table")
                else:
                    # Create the data_room table with enhanced fields
                    cursor.execute("""
                        CREATE TABLE data_room (
                            id SERIAL PRIMARY KEY,
                            comparison_id INTEGER REFERENCES comparison_results(id),
                            startup_name TEXT NOT NULL,
                            thesis_fit_score INTEGER,
                            one_liner TEXT,
                            tags TEXT[],
                            signal_strength JSONB,
                            innovation_index JSONB,
                            market_pulse JSONB,
                            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            CONSTRAINT data_room_comparison_id_key UNIQUE (comparison_id)
                        );
                    """)
                    
                    logger.info("✅ Created data_room table with enhanced fields")
                
                # Create missing_data_flags table if it doesn't exist
                cursor.execute("""
                    SELECT EXISTS (
                        SELECT FROM information_schema.tables 
                        WHERE table_name = 'missing_data_flags'
                    );
                """)
                
                missing_data_flags_exists = cursor.fetchone()[0]
                
                if not missing_data_flags_exists:
                    cursor.execute("""
                        CREATE TABLE missing_data_flags (
                            id SERIAL PRIMARY KEY,
                            comparison_id INTEGER REFERENCES comparison_results(id),
                            section_name TEXT NOT NULL,
                            is_missing BOOLEAN DEFAULT FALSE,
                            notes TEXT,
                            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            CONSTRAINT missing_data_flags_comparison_id_section_name_key
                            UNIQUE (comparison_id, section_name)
                        );
                    """)
                    
                    logger.info("✅ Created missing_data_flags table")
                
                conn.commit()
                logger.info("✅ Database schema update completed successfully")
                
    except Exception as e:
        logger.error(f"❌ Error updating database schema: {str(e)}", exc_info=True)
        raise

def migrate_existing_data():
    """
    Migrates existing analysis data to the new format.
    This converts legacy comparison_result data to the enhanced structure.
    """
    from database_utils import get_db_connection
    import logging
    import json
    
    logger = logging.getLogger(__name__)
    logger.info("Starting data migration to enhanced format...")
    
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                # Check if we have any data to migrate
                cursor.execute("""
                    SELECT EXISTS (
                        SELECT FROM comparison_results
                        WHERE comparison_result IS NOT NULL
                        AND (executive_summary IS NULL OR signal_strength IS NULL)
                    );
                """)
                
                has_data_to_migrate = cursor.fetchone()[0]
                
                if not has_data_to_migrate:
                    logger.info("✅ No data needs migration")
                    return
                
                # Get records that need migration
                cursor.execute("""
                    SELECT 
                        id, 
                        comparison_result, 
                        market_fit_score,
                        traction_score,
                        tech_maturity_score,
                        team_strength_score, 
                        financial_viability_score,
                        thesis_fit_score,
                        startup_name
                    FROM comparison_results
                    WHERE comparison_result IS NOT NULL
                    AND (executive_summary IS NULL OR signal_strength IS NULL)
                    LIMIT 100;  -- Process in batches
                """)
                
                records = cursor.fetchall()
                logger.info(f"Found {len(records)} records to migrate")
                
                for record in records:
                    record_id = record[0]
                    logger.info(f"Migrating record ID: {record_id}")
                    
                    # Parse the JSON fields
                    comparison_result = record[1]
                    if isinstance(comparison_result, str):
                        try:
                            comparison_result = json.loads(comparison_result)
                        except json.JSONDecodeError:
                            logger.warning(f"Could not parse comparison_result for ID {record_id}")
                            continue
                    
                    # Extract scores
                    market_fit_score = record[2]
                    traction_score = record[3]
                    tech_maturity_score = record[4]
                    team_strength_score = record[5]
                    financial_viability_score = record[6]
                    thesis_fit_score = record[7]
                    startup_name = record[8]
                    
                    # Parse component scores if they're strings
                    for i, score in enumerate([market_fit_score, traction_score, tech_maturity_score, team_strength_score, financial_viability_score]):
                        if score and isinstance(score, str):
                            try:
                                parsed_score = json.loads(score)
                                if i == 0: market_fit_score = parsed_score
                                elif i == 1: traction_score = parsed_score
                                elif i == 2: tech_maturity_score = parsed_score
                                elif i == 3: team_strength_score = parsed_score
                                elif i == 4: financial_viability_score = parsed_score
                            except json.JSONDecodeError:
                                pass
                    
                    # Create enhanced format components
                    
                    # 1. Signal Strength (from market fit)
                    signal_strength = {
                        "score": float(market_fit_score.get("score", 50)) if isinstance(market_fit_score, dict) else 50,
                        "label": market_fit_score.get("label", "Moderate") if isinstance(market_fit_score, dict) else "Moderate",
                        "explanation": "Problem Statement & Credibility Check",
                        "analysis": market_fit_score.get("analysis", "Migrated from legacy format") if isinstance(market_fit_score, dict) else "Migrated from legacy format"
                    }
                    
                    # 2. Innovation Index (from tech maturity and team strength)
                    tech_score = float(tech_maturity_score.get("score", 50)) if isinstance(tech_maturity_score, dict) else 50
                    team_score = float(team_strength_score.get("score", 50)) if isinstance(team_strength_score, dict) else 50
                    innovation_score = (tech_score * 0.6) + (team_score * 0.4)  # Weighted average
                    
                    innovation_index = {
                        "score": round(innovation_score),
                        "label": "High" if innovation_score >= 80 else "Moderate" if innovation_score >= 60 else "Low",
                        "explanation": "Solution & Tech Maturity",
                        "analysis": "Composite score from technology maturity and team strength evaluations"
                    }
                    
                    # 3. Market Pulse (from market fit and traction)
                    market_score = float(market_fit_score.get("score", 50)) if isinstance(market_fit_score, dict) else 50
                    traction_score_value = float(traction_score.get("score", 50)) if isinstance(traction_score, dict) else 50
                    market_pulse_score = (market_score * 0.6) + (traction_score_value * 0.4)  # Weighted average
                    
                    market_pulse = {
                        "score": round(market_pulse_score),
                        "label": "High" if market_pulse_score >= 80 else "Moderate" if market_pulse_score >= 60 else "Low",
                        "explanation": "Market Opportunity & Business Model",
                        "analysis": "Composite score from market fit and traction evaluations"
                    }
                    
                    # 4. Thesis Fit (overall score)
                    thesis_fit = {
                        "score": thesis_fit_score or 50,
                        "label": "Strong" if thesis_fit_score >= 80 else "Moderate" if thesis_fit_score >= 60 else "Low" if thesis_fit_score >= 40 else "Weak",
                        "explanation": "Scoring & Alignment to Investor Criteria",
                        "analysis": "Overall thesis fit score based on component evaluations"
                    }
                    
                    # 5. Executive Summary
                    executive_summary = {
                        "TheSprintFit Investment Report": startup_name or "Unknown Startup",
                        "Investor Profile": comparison_result.get("investor_data", {}).get("investor_type", "Unknown"),
                        "Thesis Fit Score": f"{thesis_fit_score or 50}% Alignment",
                        "Signal Strength": f"{signal_strength['label']}; {signal_strength['analysis']}",
                        "Innovation Index": f"{innovation_index['label']}; {innovation_index['analysis']}",
                        "Market Pulse": f"{market_pulse['label']}; {market_pulse['analysis']}",
                        "Thesis Fit Assessment": f"{thesis_fit['score']}% match; {thesis_fit['analysis']}"
                    }
                    
                    # 6. Extract strengths and weaknesses
                    strengths = []
                    weaknesses = []
                    
                    # From market_fit_score
                    if isinstance(market_fit_score, dict) and "strengths" in market_fit_score:
                        strengths.extend(market_fit_score["strengths"][:1])
                    if isinstance(market_fit_score, dict) and "weaknesses" in market_fit_score:
                        weaknesses.extend(market_fit_score["weaknesses"][:1])
                        
                    # From traction_score
                    if isinstance(traction_score, dict) and "strengths" in traction_score:
                        strengths.extend(traction_score["strengths"][:1])
                    if isinstance(traction_score, dict) and "weaknesses" in traction_score:
                        weaknesses.extend(traction_score["weaknesses"][:1])
                        
                    # From tech_maturity_score
                    if isinstance(tech_maturity_score, dict) and "strengths" in tech_maturity_score:
                        strengths.extend(tech_maturity_score["strengths"][:1])
                    if isinstance(tech_maturity_score, dict) and "weaknesses" in tech_maturity_score:
                        weaknesses.extend(tech_maturity_score["weaknesses"][:1])
                        
                    # From team_strength_score
                    if isinstance(team_strength_score, dict) and "strengths" in team_strength_score:
                        strengths.extend(team_strength_score["strengths"][:1])
                    if isinstance(team_strength_score, dict) and "weaknesses" in team_strength_score:
                        weaknesses.extend(team_strength_score["weaknesses"][:1])
                    
                    # Limit to max 5 strengths/weaknesses
                    strengths = strengths[:5]
                    weaknesses = weaknesses[:5]
                    
                    strengths_and_weaknesses = {
                        "strengths": strengths,
                        "weaknesses": weaknesses
                    }
                    
                    # 7. Detailed analysis
                    detailed_analysis = {
                        "Signal Strength": signal_strength,
                        "Innovation Index": innovation_index,
                        "Market Pulse": market_pulse,
                        "Thesis Fit": thesis_fit
                    }
                    
                    # Update the record with the enhanced format
                    cursor.execute("""
                        UPDATE comparison_results
                        SET 
                            executive_summary = %s,
                            detailed_analysis = %s,
                            signal_strength = %s,
                            innovation_index = %s,
                            market_pulse = %s,
                            thesis_fit = %s,
                            strengths_and_weaknesses = %s
                        WHERE id = %s
                    """, (
                        json.dumps(executive_summary),
                        json.dumps(detailed_analysis),
                        json.dumps(signal_strength),
                        json.dumps(innovation_index),
                        json.dumps(market_pulse),
                        json.dumps(thesis_fit),
                        json.dumps(strengths_and_weaknesses),
                        record_id
                    ))
                    
                    logger.info(f"✅ Migrated record ID: {record_id}")
                
                conn.commit()
                logger.info(f"✅ Successfully migrated {len(records)} records")
                
                # Check if there are more records to migrate
                cursor.execute("""
                    SELECT COUNT(*)
                    FROM comparison_results
                    WHERE comparison_result IS NOT NULL
                    AND (executive_summary IS NULL OR signal_strength IS NULL)
                """)
                
                remaining = cursor.fetchone()[0]
                if remaining > 0:
                    logger.info(f"There are {remaining} more records to migrate. Run this function again to continue.")
                else:
                    logger.info("✅ All records have been migrated to the enhanced format")
    
    except Exception as e:
        logger.error(f"❌ Error migrating data: {str(e)}", exc_info=True)
        raise