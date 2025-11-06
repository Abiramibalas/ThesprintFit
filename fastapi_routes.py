import fitz
from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Depends, Body, status,Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional, Union
from psycopg2.extras import RealDictCursor
import json
import logging
import boto3
import os
from datetime import datetime
import time

import pytesseract
import platform
# Detect OS and set the Tesseract path accordingly
if platform.system() == "Linux":
    pytesseract.pytesseract.tesseract_cmd = "/usr/bin/tesseract"
elif platform.system() == "Windows":
    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Import your database utilities
from database_utils import get_db_connection, download_pdf_from_s3, extract_text_from_pdf, store_analysis_result, inspect_table_columns,fix_database_schema, extract_text_with_mistral_ocr, extract_text_with_pytesseract,store_pdf_text_in_database

# Import agent-based analysis system
# Import investment analysis function
from investment_analysis import run_investment_analysis

from existing_routes.authentication_routes import get_current_user

logger = logging.getLogger(__name__)

# AWS S3 Config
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

# Pydantic models
class InvestorData(BaseModel):
    investor_type: str
    investment_experience: str
    investment_focus_areas: List[str]
    primary_impact_areas: str
    geographical_preferences: List[str]
    startup_stages: List[str]
    business_models: List[str]
    target_roi: float
    exit_horizon: int
    check_size_min: int
    check_size_max: int
    preferred_ownership: float
    revenue_milestones: str
    monthly_recurring_revenue: int
    tam: int
    som: int
    sam: int
    traction_revenue_market: str
    technology_scalability: List[str]

class CompareRequest(BaseModel):
    s3_url: str
    investor_id: int
    pitch_deck_id: int
    startup_name: Optional[str] = None
    

class ComparisonFilter(BaseModel):
    min_score: Optional[int] = None
    max_score: Optional[int] = None
    startup_stages: Optional[List[str]] = None
    investor_type: Optional[str] = None
    tech_areas: Optional[List[str]] = None

class ExtractTextRequest(BaseModel):
    s3_url: str
    use_mistral: Optional[bool] = True
    investor_id: Optional[int] = 0

# FastAPI app
app = FastAPI()

# CORS Middleware - Use your existing configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://poc.thesprintfit.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="signin")

# Routes related to the new agent-based system

@app.post("/upload-pitch/")
async def upload_pitch(file: UploadFile = File(...), investor_id: int = None):
    """Upload a pitch deck PDF to S3 and return the S3 URL."""
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    file_content = await file.read()
    file_size = len(file_content)

    if file_size > 50 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File size must be under 50MB")

    try:
        file_extension = file.filename.split(".")[-1]
        s3_filename = f"pitch_deck_{int(datetime.utcnow().timestamp())}.{file_extension}"

        s3_client.put_object(
            Bucket=S3_BUCKET_NAME,
            Key=s3_filename,
            Body=file_content,
            ContentType="application/pdf"
        )

        file_url = f"{S3_BASE_URL}{s3_filename}"
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO pitch_decks (s3_url, extracted_text, investor_id, upload_date)
                    VALUES (%s, %s, %s, %s)
                    RETURNING pitch_id;
                """, (file_url, "", investor_id, datetime.utcnow()))  # Assuming extracted_text is initially empty
                
                pitch_id = cursor.fetchone()[0]  # Get the ID of the newly inserted record
                conn.commit()

        return {
            "s3_url": file_url,
            "pitch_id": pitch_id,
            "investor_id": investor_id,
            "message": "Pitch deck uploaded successfully"
        }

    except Exception as e:
        logger.error(f"Error uploading file to S3 or database: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to upload file: {str(e)}")
    
def get_primary_key_column(table_name):
    """Get the primary key column name for a given table."""
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT a.attname
                FROM   pg_index i
                JOIN   pg_attribute a ON a.attrelid = i.indrelid
                                     AND a.attnum = ANY(i.indkey)
                WHERE  i.indrelid = %s::regclass
                AND    i.indisprimary;
            """, (table_name,))
            
            result = cursor.fetchone()
            if result:
                return result[0]
            return None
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

# import pytesseract
# #For Linux
# pytesseract.pytesseract.tesseract_cmd = "/usr/bin/tesseract"

# @app.post("/compare-thesis-fit/")
# async def compare_thesis_fit(request: CompareRequest, use_mistral: Optional[bool] = True, current_user: dict = Depends(get_current_user)):
#     """
#     Use the agent-based system to compare investor thesis with startup pitch deck.
#     This endpoint replaces the original comparison endpoint with the enhanced agent-based analysis.
#     """
#     logger.info("? Enhanced compare-thesis-fit endpoint was hit!")
        
#     try:
#         # Get the authenticated user info
#         auth_investor_id = current_user.get("investor_id", 0)
#         investor_email = current_user.get("email", "unknown@example.com")
        
#         logger.info(f"Processing request for investor ID: {request.investor_id}, authenticated user: {investor_email}")
        
#         # Validate inputs
#         if not request.s3_url:
#             logger.error("? s3_url is missing in request!")
#             raise HTTPException(status_code=400, detail="Missing s3_url in request.")
        
#         # Fetch investor data from the database using the provided investor_id
#         investor_data = {}
#         with get_db_connection() as conn:
#             with conn.cursor(cursor_factory=RealDictCursor) as cursor:
#                 # First, inspect the table columns to find the correct primary key
#                 cursor.execute("""
#                     SELECT column_name 
#                     FROM information_schema.columns 
#                     WHERE table_name = 'investor_profiles';
#                 """)
#                 columns = [col['column_name'] for col in cursor.fetchall()]
#                 logger.info(f"Available columns in investor_profiles: {columns}")
                
#                 # Try to find a suitable ID column - common names for primary keys
#                 id_column = None
#                 for possible_id in ['investor_id', 'profile_id', 'uid', 'user_id', 'id']:
#                     if possible_id in columns:
#                         id_column = possible_id
#                         break
                        
#                 if not id_column:
#                     logger.error("? Could not find an ID column in investor_profiles table")
#                     logger.error(f"Available columns: {columns}")
#                     raise HTTPException(status_code=500, detail="Schema error: Could not identify ID column in investor_profiles table")
                    
#                 logger.info(f"Using '{id_column}' as ID column for investor_profiles table")
                
#                 # Now use the correct column name in the query
#                 query = f"""
#                     SELECT * FROM investor_profiles WHERE {id_column} = %s
#                 """
                
#                 cursor.execute(query, (request.investor_id,))
#                 investor_record = cursor.fetchone()
                
#                 if not investor_record:
#                     logger.error(f"? Investor with ID {request.investor_id} not found")
#                     raise HTTPException(status_code=404, detail=f"Investor with ID {request.investor_id} not found")
                
#                 # Convert database record to the format expected by run_investment_analysis
#                 investor_data = {
#                     "investor_type": investor_record.get("investor_type", ""),
#                     "investment_experience": investor_record.get("investment_experience", ""),
#                     "investment_focus_areas": investor_record.get("investment_focus_areas", []),
#                     "primary_impact_areas": investor_record.get("primary_impact_areas", ""),
#                     "geographical_preferences": investor_record.get("geographical_preferences", []),
#                     "startup_stages": investor_record.get("startup_stages", []),
#                     "business_models": investor_record.get("business_models", []),
#                     "target_roi": float(investor_record.get("target_roi", 0)),
#                     "exit_horizon": int(investor_record.get("exit_horizon", 0)),
#                     "check_size_min": int(investor_record.get("check_size_min", 0)),
#                     "check_size_max": int(investor_record.get("check_size_max", 0)),
#                     "preferred_ownership": float(investor_record.get("preferred_ownership", 0)),
#                     "revenue_milestones": investor_record.get("revenue_milestones", ""),
#                     "monthly_recurring_revenue": int(investor_record.get("monthly_recurring_revenue", 0)),
#                     "tam": int(investor_record.get("tam", 0)),
#                     "som": int(investor_record.get("som", 0)),
#                     "sam": int(investor_record.get("sam", 0)),
#                     "traction_revenue_market": investor_record.get("traction_revenue_market", ""),
#                     "technology_scalability": investor_record.get("technology_scalability", [])
#                 }
        
#         # Download and extract text from the PDF
#         logger.info(f"?? Downloading PDF from S3: {request.s3_url}")
#         try:
#             pdf_bytes = download_pdf_from_s3(request.s3_url)
            
#             if use_mistral :
#                 try:
#                     extracted_text = extract_text_with_mistral_ocr(pdf_bytes)
#                     raise Exception("Simulated Mistral OCR failure")  # Force Mistral OCR to fail
                    
#                     # if extracted_text:
#                     #     # Store the Mistral OCR result
#                     #     store_pdf_text_in_database(request.s3_url, extracted_text, request.investor_id)
#                     # else:
#                     #     raise Exception("Mistral OCR returned empty text")
                
#                 except Exception as mistral_error:
#                     logger.error(f"Mistral OCR failed: {mistral_error}. Falling back to PyTesseract.")
#                     extracted_text = extract_text_with_pytesseract(pdf_bytes)

#                     if extracted_text:
#                         store_pdf_text_in_database(request.s3_url, extracted_text, request.investor_id)
#                     else:
#                         logger.warning("?? PyTesseract extraction failed, falling back to default extraction method.")
#                         extracted_text = extract_text_from_pdf(pdf_bytes, s3_url=request.s3_url, investor_id=request.investor_id)
            
#             else:
#                 extracted_text = extract_text_from_pdf(pdf_bytes, s3_url=request.s3_url, investor_id=request.investor_id)

#         except Exception as e:
#             logger.error(f"Failed to process the PDF: {e}")
        
#         # Store in database and get comparison_id
#         with get_db_connection() as conn:
#             cursor = conn.cursor()
            
#             # First, check if the table exists
#             cursor.execute("""
#                 SELECT EXISTS (
#                     SELECT FROM information_schema.tables 
#                     WHERE table_name = 'comparison_results'
#                 );
#             """)
#             table_exists = cursor.fetchone()[0]
            
#             if not table_exists:
#                 logger.error("? comparison_results table does not exist!")
#                 raise HTTPException(status_code=500, detail="Database schema error: comparison_results table not found")
            
#             # Inspect columns
#             columns = inspect_table_columns('comparison_results')
            
#             # Determine primary key column - try common names
#             pk_column = None
#             for possible_pk in ['id', 'comparison_id', 'comparison_results_id']:
#                 if possible_pk in columns:
#                     pk_column = possible_pk
#                     break
                    
#             if not pk_column:
#                 logger.error("? Could not identify primary key column in comparison_results table")
#                 logger.error(f"Available columns: {columns}")
#                 raise HTTPException(status_code=500, detail="Database schema error: could not identify primary key column")
                
#             logger.info(f"Using '{pk_column}' as primary key column")
            
#             # Now insert the record
#             insert_columns = []
#             insert_values = []
            
#             # Add investor_data if column exists
#             if 'investor_data' in columns:
#                 insert_columns.append('investor_data')
#                 insert_values.append(json.dumps(investor_data))
            
#             # Add s3_url if column exists
#             if 's3_url' in columns:
#                 insert_columns.append('s3_url')
#                 insert_values.append(request.s3_url)
            
#             # Add startup_name if column exists
#             if 'startup_name' in columns:
#                 insert_columns.append('startup_name')
#                 insert_values.append(request.startup_name or "Unknown Startup")
            
#             # Add investor_id to link the analysis to the specific investor
#             if 'investor_id' in columns:
#                 insert_columns.append('investor_id')
#                 insert_values.append(request.investor_id)

#             if 'pitch_deck_id' in columns and request.pitch_deck_id is not None:
#                 insert_columns.append('pitch_deck_id')
#                 insert_values.append(request.pitch_deck_id)
#             else:
#                 logger.warning(f"?? pitch_deck_id not saved: column exists in table: {'pitch_deck_id' in columns}, value provided: {request.pitch_deck_id is not None}")
            
#             # Construct dynamic INSERT query
#             column_str = ', '.join(insert_columns)
#             placeholder_str = ', '.join(['%s'] * len(insert_columns))
            
#             insert_query = f"""
#                 INSERT INTO comparison_results 
#                 ({column_str})
#                 VALUES ({placeholder_str})
#                 RETURNING {pk_column}
#             """
           
#             logger.info(f"Executing INSERT: {insert_query}")
#             cursor.execute(insert_query, insert_values)

#             # Get the inserted ID directly from the RETURNING clause
#             result = cursor.fetchone()
#             comparison_id = result[0] if result else None
                
#             conn.commit()
            
#             if not comparison_id:
#                 logger.error("? Failed to get comparison ID after insertion")
#                 raise HTTPException(status_code=500, detail="Failed to create database record")
            
#             logger.info(f"? Created initial comparison record with ID: {comparison_id}")
        
#         # Run the enhanced analysis workflow with the sequential architecture
#         analysis_result = run_investment_analysis(
#             request.s3_url,
#             investor_data,  # Using the investor data fetched from database
#             extracted_text,
#             request.startup_name
#         )
        
#         if not analysis_result:
#             logger.error("? Analysis result is empty")
#             raise HTTPException(status_code=500, detail="Analysis failed to produce results")
        
#         # Add the comparison ID to the result
#         analysis_result["id"] = comparison_id
        
#         # Store the complete analysis result
#         store_result_success = store_analysis_result(comparison_id, analysis_result)
        
#         if not store_result_success:
#             logger.warning("?? Failed to store analysis result in database, but returning result to client")
        
#         logger.info(f"? Analysis completed and stored with ID: {comparison_id}")
#         return analysis_result
        
#     except Exception as e:
#         logger.error(f"? Error in enhanced compare-thesis-fit endpoint: {str(e)}", exc_info=True)
#         import traceback
#         detailed_error = f"Analysis failed: {str(e)}\n{traceback.format_exc()}"
#         logger.error(detailed_error)
#         raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
    

@app.get("/analysis/{analysis_id}")
async def get_analysis(
    analysis_id: int, 
    investor_id: int = Query(..., description="ID of the investor who owns the analysis"),
    current_user: dict = Depends(get_current_user)
):
    """
    Get the complete analysis for a specific comparison.
    
    Requires both the analysis_id and the investor_id.
    """
    try:
        # Get the authenticated user info
        auth_investor_id = current_user.get("investor_id", 0)
        investor_email = current_user.get("email", "unknown@example.com")
        
        logger.info(f"Getting analysis {analysis_id} for investor ID: {investor_id}, authenticated user: {investor_email}")
        
        with get_db_connection() as conn:
            # First, identify the primary key column name for comparison_results
            with conn.cursor() as schema_cursor:
                schema_cursor.execute("""
                    SELECT a.attname
                    FROM   pg_index i
                    JOIN   pg_attribute a ON a.attrelid = i.indrelid
                                         AND a.attnum = ANY(i.indkey)
                    WHERE  i.indrelid = 'comparison_results'::regclass
                    AND    i.indisprimary;
                """)
                
                result = schema_cursor.fetchone()
                if not result:
                    # If we can't determine the primary key, try common options
                    pk_column = None
                    for possible_pk in ['id', 'comparison_id', 'comparison_results_id']:
                        schema_cursor.execute(f"""
                            SELECT EXISTS (
                                SELECT FROM information_schema.columns 
                                WHERE table_name = 'comparison_results' AND column_name = '{possible_pk}'
                            );
                        """)
                        if schema_cursor.fetchone()[0]:
                            pk_column = possible_pk
                            break
                            
                    if not pk_column:
                        raise HTTPException(status_code=500, detail="Could not identify primary key column")
                else:
                    pk_column = result[0]
            
            logger.info(f"Using '{pk_column}' as primary key column for comparison_results")
            
            # Get the primary key column for investor_profiles
            with conn.cursor() as inv_schema_cursor:
                # Try to get the primary key column name
                inv_schema_cursor.execute("""
                    SELECT a.attname
                    FROM   pg_index i
                    JOIN   pg_attribute a ON a.attrelid = i.indrelid
                                         AND a.attnum = ANY(i.indkey)
                    WHERE  i.indrelid = 'investor_profiles'::regclass
                    AND    i.indisprimary;
                """)
                
                inv_result = inv_schema_cursor.fetchone()
                if not inv_result:
                    # If we can't determine the primary key, try common options
                    inv_pk_column = None
                    for possible_pk in ['investor_id', 'id', 'profile_id', 'uid']:
                        inv_schema_cursor.execute(f"""
                            SELECT EXISTS (
                                SELECT FROM information_schema.columns 
                                WHERE table_name = 'investor_profiles' AND column_name = '{possible_pk}'
                            );
                        """)
                        if inv_schema_cursor.fetchone()[0]:
                            inv_pk_column = possible_pk
                            break
                            
                    if not inv_pk_column:
                        logger.warning("Could not identify primary key column for investor_profiles, using 'investor_id' as fallback")
                        inv_pk_column = 'investor_id'  # Fallback to a common name
                else:
                    inv_pk_column = inv_result[0]
                
                logger.info(f"Using '{inv_pk_column}' as primary key column for investor_profiles")
            
            # Now use a RealDictCursor for the actual data query to get field names
            with conn.cursor(cursor_factory=RealDictCursor) as data_cursor:
                # Get all relevant data for the analysis with the specific investor_id
                query = f"""
                    SELECT 
                        cr.{pk_column},  -- Don't use 'as id' to avoid name conflicts or case sensitivity issues
                        cr.s3_url,
                        cr.startup_name, 
                        cr.investor_id,
                        cr.comparison_result,
                        cr.executive_summary,
                        cr.detailed_analysis,
                        cr.thesis_fit_score,
                        cr.signal_strength,
                        cr.innovation_index,
                        cr.market_pulse,
                        cr.thesis_fit,
                        cr.strengths_and_weaknesses,
                        cr.recommendation,
                        cr.creation_date,
                        inv.investor_type,
                        inv.investment_experience,
                        inv.investment_focus_areas,
                        inv.primary_impact_areas,
                        inv.geographical_preferences,
                        inv.startup_stages,
                        inv.business_models,
                        inv.target_roi,
                        inv.exit_horizon,
                        inv.check_size_min,
                        inv.check_size_max,
                        inv.preferred_ownership,
                        inv.revenue_milestones,
                        inv.monthly_recurring_revenue,
                        inv.tam,
                        inv.som,
                        inv.sam,
                        inv.traction_revenue_market,
                        inv.technology_scalability
                    FROM comparison_results cr
                    LEFT JOIN investor_profiles inv ON cr.investor_id = inv.{inv_pk_column}
                    WHERE cr.{pk_column} = %s AND cr.investor_id = %s
                """
                
                data_cursor.execute(query, (analysis_id, investor_id))
                result = data_cursor.fetchone()
                
                if not result:
                    raise HTTPException(
                        status_code=404, 
                        detail=f"Analysis with ID {analysis_id} for investor {investor_id} not found"
                    )
                
                # Log the keys available in the result for debugging
                logger.info(f"Available keys in result: {list(result.keys())}")
                
                # Check authorization - users should only be able to access their own analyses 
                # or analyses they have permission to view
                if auth_investor_id != 0 and auth_investor_id != investor_id:
                    # Here you could add logic to check if the user has permission to view this analysis
                    # For example, if they are part of the same organization, etc.
                    logger.warning(f"User with investor_id {auth_investor_id} attempted to access analysis belonging to investor_id {investor_id}")
                    
                    # For stricter access control, uncomment the line below
                    # raise HTTPException(status_code=403, detail="Not authorized to access this analysis")
                
                # Parse JSON fields - handle both string and JSON objects
                for field in ['comparison_result', 'executive_summary', 'detailed_analysis', 
                             'signal_strength', 'innovation_index', 'market_pulse', 
                             'thesis_fit', 'strengths_and_weaknesses']:
                    if result.get(field) and isinstance(result[field], str):
                        try:
                            result[field] = json.loads(result[field])
                        except json.JSONDecodeError:
                            logger.warning(f"?? Could not parse {field} as JSON for ID {analysis_id}")
                
                # Format investor data
                investor_data = {
                    "id": investor_id,
                    "investor_type": result.get("investor_type", ""),
                    "investment_experience": result.get("investment_experience", ""),
                    "investment_focus_areas": result.get("investment_focus_areas", []),
                    "primary_impact_areas": result.get("primary_impact_areas", ""),
                    "geographical_preferences": result.get("geographical_preferences", []),
                    "startup_stages": result.get("startup_stages", []),
                    "business_models": result.get("business_models", []),
                    "target_roi": result.get("target_roi", 0),
                    "exit_horizon": result.get("exit_horizon", 0),
                    "check_size_min": result.get("check_size_min", 0),
                    "check_size_max": result.get("check_size_max", 0),
                    "preferred_ownership": result.get("preferred_ownership", 0),
                    "revenue_milestones": result.get("revenue_milestones", ""),
                    "monthly_recurring_revenue": result.get("monthly_recurring_revenue", 0),
                    "tam": result.get("tam", 0),
                    "som": result.get("som", 0),
                    "sam": result.get("sam", 0),
                    "traction_revenue_market": result.get("traction_revenue_market", ""),
                    "technology_scalability": result.get("technology_scalability", [])
                }
                
                # Remove investor fields from the result to avoid duplication
                for field in investor_data.keys():
                    if field in result:
                        del result[field]
                
                # Ensure startup_name is a plain string, not JSON
                if result.get('startup_name') and isinstance(result.get('startup_name'), str):
                    # Check if it's a JSON string like "\"Unknown Startup\""
                    if result['startup_name'].startswith('"') and result['startup_name'].endswith('"'):
                        try:
                            result['startup_name'] = json.loads(result['startup_name'])
                        except json.JSONDecodeError:
                            # Keep it as is if it's not valid JSON
                            pass
                
                # Add the pitch deck URL
                pitch_deck_url = result.get('s3_url', '')
                
                # Format the creation date
                creation_date = result.get('creation_date')
                if creation_date:
                    creation_date = creation_date.isoformat()
                
                # Get the actual ID value using the determined primary key column
                record_id = result.get(pk_column, analysis_id)
                
                # Return the complete analysis with organized data
                response_data = {
                    "id": record_id,
                    "startup_name": result.get('startup_name', 'Unknown Startup'),
                    "investor_id": investor_id,
                    "investor_data": investor_data,
                    "thesis_fit_score": result.get('thesis_fit_score', 0),
                    "executive_summary": result.get('executive_summary', {}),
                    "detailed_analysis": {
                        "Signal Strength": result.get('signal_strength', {}),
                        "Innovation Index": result.get('innovation_index', {}),
                        "Market Pulse": result.get('market_pulse', {}),
                        "Thesis Fit": result.get('thesis_fit', {})
                    },
                    "strengths_and_weaknesses": result.get('strengths_and_weaknesses', {}),
                    "recommendation": result.get('recommendation', ''),
                    "full_result": result.get('comparison_result', {}),
                    "pitch_deck_url": pitch_deck_url,
                    "created_at": creation_date
                }
                
                return response_data
            
    except Exception as e:
        logger.error(f"? Error fetching analysis: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error fetching analysis: {str(e)}")
    
                
@app.get("/dataroom/user-pitch-decks")
async def get_user_pitch_decks(
    current_user: dict = Depends(get_current_user)
):
    """Fetch all pitch decks for the authenticated user with pitch_id and updated_date."""
    try:
        investor_id = current_user.get("investor_id")
        if not investor_id:
            raise HTTPException(status_code=401, detail="Invalid authentication")
        
        query = """
            SELECT id AS pitch_id, s3_url, upload_date AS updated_date
            FROM pitch_decks
            WHERE investor_id = %s
            ORDER BY upload_date DESC
        """
        params = [investor_id]
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            pitch_decks = cursor.fetchall()
        
        return {"pitch_decks": pitch_decks}
    except Exception as e:
        logger.error(f"Error fetching user pitch decks: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal Server Error")
    
@app.get("/thesis-fit-breakdown/{analysis_id}")
async def get_thesis_fit_breakdown(analysis_id: int):
    """Get the breakdown of thesis fit scores for visualization."""
    try:
        with get_db_connection() as conn:
            # First, identify the primary key column name - use a regular cursor for this
            with conn.cursor() as schema_cursor:
                schema_cursor.execute("""
                    SELECT a.attname
                    FROM   pg_index i
                    JOIN   pg_attribute a ON a.attrelid = i.indrelid
                                         AND a.attnum = ANY(i.indkey)
                    WHERE  i.indrelid = 'comparison_results'::regclass
                    AND    i.indisprimary;
                """)
                
                result = schema_cursor.fetchone()
                if not result:
                    # If we can't determine the primary key, try common options
                    pk_column = None
                    for possible_pk in ['id', 'comparison_id', 'comparison_results_id']:
                        schema_cursor.execute(f"""
                            SELECT EXISTS (
                                SELECT FROM information_schema.columns 
                                WHERE table_name = 'comparison_results' AND column_name = '{possible_pk}'
                            );
                        """)
                        if schema_cursor.fetchone()[0]:
                            pk_column = possible_pk
                            break
                            
                    if not pk_column:
                        raise HTTPException(status_code=500, detail="Could not identify primary key column")
                else:
                    pk_column = result[0]
            
            logger.info(f"Using '{pk_column}' as primary key column for comparison_results")
            
            # Now use a RealDictCursor for the actual data query
            with conn.cursor(cursor_factory=RealDictCursor) as data_cursor:
                # Use the identified primary key in the query
                query = f"""
                    SELECT 
                        thesis_fit_score,
                        market_fit_score->>'score' as market_fit_score,
                        traction_score->>'score' as traction_score,
                        tech_maturity_score->>'score' as tech_maturity_score,
                        team_strength_score->>'score' as team_strength_score,
                        financial_viability_score->>'score' as financial_viability_score,
                        startup_name
                    FROM comparison_results
                    WHERE {pk_column} = %s
                """
                
                data_cursor.execute(query, (analysis_id,))
                
                result = data_cursor.fetchone()
                
                if not result:
                    raise HTTPException(status_code=404, detail="Analysis not found")
                
                # Convert string scores to numbers
                result["market_fit_score"] = float(result["market_fit_score"]) if result["market_fit_score"] else 0
                result["traction_score"] = float(result["traction_score"]) if result["traction_score"] else 0
                result["tech_maturity_score"] = float(result["tech_maturity_score"]) if result["tech_maturity_score"] else 0
                result["team_strength_score"] = float(result["team_strength_score"]) if result["team_strength_score"] else 0
                result["financial_viability_score"] = float(result["financial_viability_score"]) if result["financial_viability_score"] else 0
                
                # Calculate weighted components for visualization
                result["weighted_components"] = {
                    "Market Fit (25%)": result["market_fit_score"] * 0.25,
                    "Traction (20%)": result["traction_score"] * 0.20,
                    "Tech & Product (20%)": result["tech_maturity_score"] * 0.20,
                    "Team (15%)": result["team_strength_score"] * 0.15,
                    "Financial (20%)": result["financial_viability_score"] * 0.20
                }
                
                return result
                
    except Exception as e:
        logger.error(f"? Error fetching thesis fit breakdown: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error fetching thesis fit breakdown: {str(e)}")

@app.get("/pitch/{investor_id}")
async def get_pitch(investor_id: int):
    """Retrieve all pitch decks for an investor."""
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT pitch_deck_id, startup_name, s3_url, creation_date, id, investor_id 
                    FROM public.comparison_results
                    WHERE investor_id = %s AND pitch_deck_id IS NOT NULL;
                """, (investor_id,))
                
                results = cursor.fetchall()

                if not results:
                    raise HTTPException(status_code=404, detail="Pitch deck not found")

                columns = ["pitch_deck_id", "startup_name", "s3_url", "creation_date", "id", "investor_id"]
                pitch_data_list = []

                for row in results:
                    pitch_data = dict(zip(columns, row))
                    
                    # Convert datetime to string for JSON serialization
                    if isinstance(pitch_data["creation_date"], datetime):
                        pitch_data["creation_date"] = pitch_data["creation_date"].isoformat()

                    pitch_data_list.append(pitch_data)

                return {"pitch_decks": pitch_data_list}

    except Exception as e:
        logger.error(f"Error retrieving pitch deck: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve pitch deck")
    

# ======================= UPDATED COMPARE THESIS FIT ENDPOINT ======================================
@app.post("/compare-thesis-fit/")
async def compare_thesis_fit(request: CompareRequest, use_mistral: Optional[bool] = True, current_user: dict = Depends(get_current_user)):
    """
    Use the agent-based system to compare investor thesis with startup pitch deck.
    This endpoint integrates the enhanced agentic workflow architecture for both parallel and sequential processing.
    """
    logger.info("🚀 Enhanced compare-thesis-fit endpoint with Agentic workflow started!")
        
    try:
        # Get the authenticated user info
        auth_investor_id = request.investor_id
        investor_email = current_user.get("email", "unknown@example.com")
        
        logger.info(f"Processing request for investor ID: {auth_investor_id}, authenticated user: {investor_email}")
        
        # Validate inputs
        if not request.s3_url:
            logger.error("❌ s3_url is missing in request!")
            raise HTTPException(status_code=400, detail="Missing s3_url in request.")
        
        # Fetch investor data from the database using the provided investor_id
        investor_data = {}
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                # First, inspect the table columns to find the correct primary key
                cursor.execute("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name = 'investor_profiles';
                """)
                columns = [col['column_name'] for col in cursor.fetchall()]
                logger.info(f"Available columns in investor_profiles: {columns}")
                
                # Try to find a suitable ID column - common names for primary keys
                id_column = None
                for possible_id in ['investor_id', 'profile_id', 'uid', 'user_id', 'id']:
                    if possible_id in columns:
                        id_column = possible_id
                        break
                        
                if not id_column:
                    logger.error("❌ Could not find an ID column in investor_profiles table")
                    logger.error(f"Available columns: {columns}")
                    raise HTTPException(status_code=500, detail="Schema error: Could not identify ID column in investor_profiles table")
                    
                logger.info(f"Using '{id_column}' as ID column for investor_profiles table")
                
                # Now use the correct column name in the query
                query = f"""
                    SELECT * FROM investor_profiles WHERE {id_column} = %s
                """
                
                cursor.execute(query, (request.investor_id,))
                investor_record = cursor.fetchone()
                
                if not investor_record:
                    logger.error(f"❌ Investor with ID {request.investor_id} not found")
                    raise HTTPException(status_code=404, detail=f"Investor with ID {request.investor_id} not found")
                
                # Convert database record to the format expected by run_investment_analysis
                investor_data = {
                    "investor_type": investor_record.get("investor_type", ""),
                    "investment_experience": investor_record.get("investment_experience", ""),
                    "investment_focus_areas": investor_record.get("investment_focus_areas", []),
                    "primary_impact_areas": investor_record.get("primary_impact_areas", ""),
                    "geographical_preferences": investor_record.get("geographical_preferences", []),
                    "startup_stages": investor_record.get("startup_stages", []),
                    "business_models": investor_record.get("business_models", []),
                    "target_roi": float(investor_record.get("target_roi", 0)),
                    "exit_horizon": int(investor_record.get("exit_horizon", 0)),
                    "check_size_min": int(investor_record.get("check_size_min", 0)),
                    "check_size_max": int(investor_record.get("check_size_max", 0)),
                    "preferred_ownership": float(investor_record.get("preferred_ownership", 0)),
                    "revenue_milestones": investor_record.get("revenue_milestones", ""),
                    "monthly_recurring_revenue": int(investor_record.get("monthly_recurring_revenue", 0)),
                    "tam": int(investor_record.get("tam", 0)),
                    "som": int(investor_record.get("som", 0)),
                    "sam": int(investor_record.get("sam", 0)),
                    "traction_revenue_market": investor_record.get("traction_revenue_market", ""),
                    "technology_scalability": investor_record.get("technology_scalability", [])
                }
        
        # Download and extract text from the PDF
        logger.info(f"📄 Downloading PDF from S3: {request.s3_url}")
        extracted_text = ""
        
        try:
            pdf_bytes = download_pdf_from_s3(request.s3_url)
            
            # Multi-method OCR approach with fallbacks
            if use_mistral:
                try:
                    raise Exception("Simulated Mistral OCR failure")  # Force Mistral OCR to fail
                    
                    # logger.info("🔍 Attempting text extraction using Mistral OCR...")
                    # extracted_text = extract_text_with_mistral_ocr(pdf_bytes)
                    
                    # if extracted_text:
                    #     # Store the Mistral OCR result
                    #     store_pdf_text_in_database(request.s3_url, extracted_text, request.investor_id)
                    #     logger.info(f"✅ Successfully extracted {len(extracted_text)} characters with Mistral OCR")
                    # else:
                    #     logger.warning("⚠️ Mistral OCR returned empty text, falling back to PyTesseract")
                    #     raise Exception("Mistral OCR returned empty text")
                
                except Exception as mistral_error:
                    logger.error(f"⚠️ Mistral OCR failed: {mistral_error}. Falling back to PyTesseract.")
                    try:
                        extracted_text = extract_text_with_pytesseract(pdf_bytes)

                        if extracted_text:
                            store_pdf_text_in_database(request.s3_url, extracted_text, request.investor_id)
                            logger.info(f"✅ Successfully extracted {len(extracted_text)} characters with PyTesseract")
                        else:
                            logger.warning("⚠️ PyTesseract extraction failed, falling back to default extraction method.")
                            extracted_text = extract_text_from_pdf(pdf_bytes, s3_url=request.s3_url, investor_id=request.investor_id)
                            logger.info(f"✅ Successfully extracted {len(extracted_text)} characters with default method")
                    except Exception as tesseract_error:
                        logger.error(f"⚠️ PyTesseract OCR failed: {tesseract_error}. Falling back to default extraction.")
                        extracted_text = extract_text_from_pdf(pdf_bytes, s3_url=request.s3_url, investor_id=request.investor_id)
                        logger.info(f"✅ Successfully extracted {len(extracted_text)} characters with default method")
            else:
                extracted_text = extract_text_from_pdf(pdf_bytes, s3_url=request.s3_url, investor_id=request.investor_id)
                logger.info(f"✅ Successfully extracted {len(extracted_text)} characters with default method")

        except Exception as e:
            logger.error(f"❌ Failed to process the PDF: {e}")
            raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")
        
        # Store initial record in database and get comparison_id
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # First, check if the table exists
            cursor.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = 'comparison_results'
                );
            """)
            table_exists = cursor.fetchone()[0]
            
            if not table_exists:
                logger.error("❌ comparison_results table does not exist!")
                raise HTTPException(status_code=500, detail="Database schema error: comparison_results table not found")
            
            # Inspect columns
            columns = inspect_table_columns('comparison_results')
            
            # Determine primary key column - try common names
            pk_column = None
            for possible_pk in ['id', 'comparison_id', 'comparison_results_id']:
                if possible_pk in columns:
                    pk_column = possible_pk
                    break
                    
            if not pk_column:
                logger.error("❌ Could not identify primary key column in comparison_results table")
                logger.error(f"Available columns: {columns}")
                raise HTTPException(status_code=500, detail="Database schema error: could not identify primary key column")
                
            logger.info(f"Using '{pk_column}' as primary key column")
            
            # Now insert the record
            insert_columns = []
            insert_values = []
            
            # Add investor_data if column exists
            if 'investor_data' in columns:
                insert_columns.append('investor_data')
                insert_values.append(json.dumps(investor_data))
            
            # Add s3_url if column exists
            if 's3_url' in columns:
                insert_columns.append('s3_url')
                insert_values.append(request.s3_url)
            
            # Add startup_name if column exists
            if 'startup_name' in columns:
                insert_columns.append('startup_name')
                insert_values.append(request.startup_name or "Unknown Startup")
            
            # Add investor_id to link the analysis to the specific investor
            if 'investor_id' in columns:
                insert_columns.append('investor_id')
                insert_values.append(request.investor_id)

            if 'pitch_deck_id' in columns and request.pitch_deck_id is not None:
                insert_columns.append('pitch_deck_id')
                insert_values.append(request.pitch_deck_id)
            else:
                logger.warning(f"⚠️ pitch_deck_id not saved: column exists in table: {'pitch_deck_id' in columns}, value provided: {request.pitch_deck_id is not None}")
            
            # Add status column to track progress if exists
            if 'status' in columns:
                insert_columns.append('status')
                insert_values.append('processing')  # Set initial status to 'processing'
            
            # Add processing_start_time if exists
            if 'processing_start_time' in columns:
                insert_columns.append('processing_start_time')
                insert_values.append(datetime.utcnow())
            
            # Construct dynamic INSERT query
            column_str = ', '.join(insert_columns)
            placeholder_str = ', '.join(['%s'] * len(insert_columns))
            
            insert_query = f"""
                INSERT INTO comparison_results 
                ({column_str})
                VALUES ({placeholder_str})
                RETURNING {pk_column}
            """
           
            logger.info(f"Executing INSERT: {insert_query}")
            cursor.execute(insert_query, insert_values)

            # Get the inserted ID directly from the RETURNING clause
            result = cursor.fetchone()
            comparison_id = result[0] if result else None
                
            conn.commit()
            
            if not comparison_id:
                logger.error("❌ Failed to get comparison ID after insertion")
                raise HTTPException(status_code=500, detail="Failed to create database record")
            
            logger.info(f"✅ Created initial comparison record with ID: {comparison_id}")
        
        # Run the enhanced analysis workflow with the thread-based parallel architecture
        # This is the main change - using the agentic workflow architecture
        logger.info("🤖 Starting enhanced agentic investment analysis workflow")
        
        try:
            # Call the agent-based analysis system
            analysis_result = run_investment_analysis(
                request.s3_url,
                investor_data,  # Using the investor data fetched from database
                extracted_text,
                request.startup_name
            )

            if not analysis_result:
                logger.error("❌ Analysis result is empty")
                raise HTTPException(status_code=500, detail="Agentic analysis failed to produce results")

            # Extract and update startup name from analysis_result
            if "pitch_deck_data" in analysis_result and analysis_result["pitch_deck_data"] and "Startup Name" in analysis_result["pitch_deck_data"]:
                startup_name = analysis_result["pitch_deck_data"]["Startup Name"]
                logger.info(f"Extracted startup name from pitch_deck_data: {startup_name}")
                analysis_result["startup_name"] = startup_name
            elif "Executive Summary" in analysis_result and analysis_result["Executive Summary"]:
                startup_name = analysis_result["Executive Summary"]
                logger.info(f"Using Executive Summary as startup name: {startup_name}")
                analysis_result["startup_name"] = startup_name
                
            # *** IMPORTANT FIX: Ensure investor_id is preserved in the result ***
            # Add investor_id explicitly to the result if it's not already there or is incorrect
            analysis_result["investor_id"] = request.investor_id

            # Add the comparison ID to the result
            analysis_result["id"] = comparison_id            
            # Update status to 'completed' if status column exists
            if 'status' in columns:
                with get_db_connection() as conn:
                    with conn.cursor() as cursor:
                        cursor.execute(f"""
                            UPDATE comparison_results 
                            SET status = 'completed', processing_end_time = %s, investor_id = %s
                            WHERE {pk_column} = %s
                        """, (datetime.utcnow(), request.investor_id, comparison_id))
                        conn.commit()
                        logger.info(f"✅ Updated status to 'completed' for comparison ID: {comparison_id}")
            
            # Log the analysis result before storing it to check the investor_id
            logger.info(f"Analysis result before storing: investor_id={analysis_result.get('investor_id')}")
            
            # Store the complete analysis result
            store_result_success = store_analysis_result(comparison_id, analysis_result)
            
            if not store_result_success:
                logger.warning("⚠️ Failed to store analysis result in database, but returning result to client")
            
            # Double-check investor_id after storing the result
            logger.info(f"Final result investor_id={analysis_result.get('investor_id')}")
            
            logger.info(f"✅ Agentic analysis completed and stored with ID: {comparison_id}")
            return analysis_result
            
        except Exception as analysis_error:
            logger.error(f"❌ Error in agentic investment analysis: {str(analysis_error)}", exc_info=True)
            
            # Update status to 'failed' if status column exists
            if 'status' in columns:
                with get_db_connection() as conn:
                    with conn.cursor() as cursor:
                        cursor.execute(f"""
                            UPDATE comparison_results 
                            SET status = 'failed', error_message = %s, processing_end_time = %s
                            WHERE {pk_column} = %s
                        """, (str(analysis_error), datetime.utcnow(), comparison_id))
                        conn.commit()
                        logger.info(f"✅ Updated status to 'failed' for comparison ID: {comparison_id}")
            
            raise HTTPException(status_code=500, detail=f"Agentic analysis failed: {str(analysis_error)}")
        
    except HTTPException as he:
        # Re-raise HTTP exceptions as they already have status codes and details
        raise he
    except Exception as e:
        logger.error(f"❌ Unhandled error in enhanced compare-thesis-fit endpoint: {str(e)}", exc_info=True)
        import traceback
        detailed_error = f"Analysis failed: {str(e)}\n{traceback.format_exc()}"
        logger.error(detailed_error)
        raise HTTPException(status_code=500, detail=f"Unhandled error in analysis: {str(e)}")