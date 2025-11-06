# existing_routes/investor_routes.py
# Contains investor profile management routes from the original code

from fastapi import APIRouter, HTTPException, UploadFile, File, Depends, status
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import logging
import psycopg2
import boto3
import os
from datetime import datetime

# Import the DB connection and authentication from your utils
from database_utils import get_db_connection
from .authentication_routes import get_current_user

# Initialize router
router = APIRouter(tags=["Investor Profiles"])

# Logger
logger = logging.getLogger(__name__)

# AWS S3 Config
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")
S3_REGION = os.getenv("S3_REGION")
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
    investor_id: int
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

@router.post("/investors/")
def create_or_update_investor(
    profile: InvestorData, 
    current_user: dict = Depends(get_current_user)
):
    """Creates or updates an investor profile"""

    email = current_user.get("email")
    if not email:
        raise HTTPException(status_code=401, detail="Authentication required")

    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                # Step 1: Get investor_id and other details from login table
                cursor.execute("""
                    SELECT investor_id, linkedin_url, investor_name, background, investment_experience
                    FROM login WHERE email = %s
                """, (email,))
                login_record = cursor.fetchone()

                if not login_record:
                    raise HTTPException(status_code=404, detail="User not found in login table")

                investor_id, linkedin_url, investor_name, background, stored_experience = login_record

                if not investor_id:
                    raise HTTPException(status_code=400, detail="Investor ID is missing in login table")

                # Prefer user-input experience if provided, otherwise use stored experience
                investment_experience = profile.investment_experience or stored_experience

                # Step 2: Check if an investor profile exists
                cursor.execute("SELECT investor_id FROM investor_profiles WHERE investor_id = %s", (investor_id,))
                existing_profile = cursor.fetchone()

                if existing_profile:
                    # Step 3: Update existing profile
                    update_query = """
                    UPDATE investor_profiles
                    SET investor_type = %s, investment_experience = %s, investment_focus_areas = %s, 
                        primary_impact_areas = %s, geographical_preferences = %s, startup_stages = %s, 
                        business_models = %s, target_roi = %s, exit_horizon = %s, check_size_min = %s, 
                        check_size_max = %s, preferred_ownership = %s, revenue_milestones = %s, 
                        monthly_recurring_revenue = %s, tam = %s, som = %s, sam = %s, 
                        traction_revenue_market = %s, technology_scalability = %s, 
                        linkedin_url = %s, investor_name = %s, background = %s, 
                        updated_at = CURRENT_TIMESTAMP
                    WHERE investor_id = %s
                    RETURNING investor_id;
                    """

                    values = (
                        profile.investor_type, investment_experience, profile.investment_focus_areas,
                        profile.primary_impact_areas, profile.geographical_preferences, profile.startup_stages,
                        profile.business_models, profile.target_roi, profile.exit_horizon, profile.check_size_min,
                        profile.check_size_max, profile.preferred_ownership, profile.revenue_milestones,
                        profile.monthly_recurring_revenue, profile.tam, profile.som, profile.sam, 
                        profile.traction_revenue_market, profile.technology_scalability, 
                        linkedin_url, investor_name, background,   
                        investor_id
                    )
                    cursor.execute(update_query, values)
                else:
                    # Step 4: Insert new investor profile
                    insert_query = """
                    INSERT INTO investor_profiles (
                        investor_id, email, investor_type, investment_experience, investment_focus_areas,
                        primary_impact_areas, geographical_preferences, startup_stages, business_models,
                        target_roi, exit_horizon, check_size_min, check_size_max, preferred_ownership,
                        revenue_milestones, monthly_recurring_revenue, tam, som, sam,
                        traction_revenue_market, technology_scalability, linkedin_url, investor_name, background,
                        created_at, updated_at
                    ) VALUES (
                        %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                        CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
                    ) RETURNING investor_id;
                    """

                    values = (
                        investor_id, email, profile.investor_type, investment_experience, profile.investment_focus_areas,
                        profile.primary_impact_areas, profile.geographical_preferences, profile.startup_stages, profile.business_models,
                        profile.target_roi, profile.exit_horizon, profile.check_size_min, profile.check_size_max, profile.preferred_ownership,
                        profile.revenue_milestones, profile.monthly_recurring_revenue, profile.tam, profile.som, profile.sam,
                        profile.traction_revenue_market, profile.technology_scalability,
                        linkedin_url, investor_name, background
                    )
                    cursor.execute(insert_query, values)

                conn.commit()

                return {
                    "investor_id": investor_id,
                    "email": email,
                    "message": "Investor profile saved successfully"
                }

    except Exception as e:
        logging.error(f"Error creating/updating investor: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Investor profile update failed: {str(e)}")
    
@router.post("/investors/{investor_id}/upload/", dependencies=[Depends(get_current_user)])
async def upload_pitch_deck(investor_id: int, file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    file_content = await file.read()
    file_size = len(file_content)

    if file_size > 50 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File size must be under 50MB")

    try:
        file_extension = file.filename.split(".")[-1]
        s3_filename = f"investor_{investor_id}_pitchdeck_{int(datetime.utcnow().timestamp())}.{file_extension}"

        s3_client.put_object(
            Bucket=S3_BUCKET_NAME,
            Key=s3_filename,
            Body=file_content,
            ContentType="application/pdf"
        )

        file_url = f"{S3_BASE_URL}{s3_filename}"

        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                query = """
                UPDATE investor_profiles 
                SET pitch_deck_url = %s 
                WHERE investor_id = %s 
                RETURNING investor_id;
                """
                cursor.execute(query, (file_url, investor_id))
                result = cursor.fetchone()
                
                if not result:
                    raise HTTPException(status_code=404, detail="Investor not found")
                
                conn.commit()
                return {"message": "Pitch deck uploaded successfully", "file_url": file_url}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/get_all_investors/")
def get_all_investors():
    query = """
    SELECT investor_id, investor_type, investment_experience, investment_focus_areas,
           geographical_preferences, startup_stages, target_roi, check_size_min,
           check_size_max, pitch_deck_url
    FROM investor_profiles
    ORDER BY investor_id DESC;
    """
    
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            try:
                cursor.execute(query)
                investors = cursor.fetchall()
                return {"investors": investors, "count": len(investors)}
            except psycopg2.Error as e:
                raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@router.get("/investors/{investor_id}", dependencies=[Depends(get_current_user)])
def get_investor_details(investor_id: int, current_user: dict = Depends(get_current_user)):
    """Retrieve investor details for a specific investor_id."""
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                # Fetch investor details from investor_profiles
                cursor.execute("""
                    SELECT investor_id, investor_type, investment_experience, investment_focus_areas,
                           primary_impact_areas, geographical_preferences, startup_stages, 
                           business_models, target_roi, exit_horizon, check_size_min, check_size_max,
                           preferred_ownership, revenue_milestones, monthly_recurring_revenue, tam,
                           som, sam, traction_revenue_market, technology_scalability
                    FROM investor_profiles
                    WHERE investor_id = %s;
                """, (investor_id,))
                
                investor_data = cursor.fetchone()

                if not investor_data:
                    raise HTTPException(status_code=404, detail="Investor profile not found")

                # Define column names
                columns = [
                    "investor_id", "investor_type", "investment_experience", "investment_focus_areas",
                    "primary_impact_areas", "geographical_preferences", "startup_stages", 
                    "business_models", "target_roi", "exit_horizon", "check_size_min", "check_size_max",
                    "preferred_ownership", "revenue_milestones", "monthly_recurring_revenue", "tam",
                    "som", "sam", "traction_revenue_market", "technology_scalability"
                ]

                # Convert result to dictionary
                investor_details = dict(zip(columns, investor_data))

                return investor_details

    except Exception as e:
        logger.error(f"Error retrieving investor details: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve investor details")