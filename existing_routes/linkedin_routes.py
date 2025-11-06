# existing_routes/linkedin_routes.py
# Contains LinkedIn scraping functionality from the original code

from fastapi import APIRouter, HTTPException, status, Body
from pydantic import BaseModel
import os
import json
import re
import time
import logging
import platform
from datetime import datetime
from typing import List, Dict, Any, Optional

# Import DB connection
from database_utils import get_db_connection
from psycopg2.extras import RealDictCursor

# Setup webdriver and scraping tools
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from bs4 import BeautifulSoup

# OpenAI import
from openai import OpenAI

# Initialize router
router = APIRouter(tags=["LinkedIn Scraping"])

# Configure logging
log = logging.getLogger("linkedin_scraper")
log.setLevel(logging.INFO)

# Create a file handler for LinkedIn scraper logs
linkedin_handler = logging.FileHandler("linkedin_scraper.log")
linkedin_handler.setFormatter(logging.Formatter(
    "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
))

# Create a stream handler for console output
stream_handler = logging.StreamHandler()
stream_handler.setFormatter(logging.Formatter(
    "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
))

# Attach handlers to LinkedIn logger
log.addHandler(linkedin_handler)
log.addHandler(stream_handler)

# Initialize OpenAI client
openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Pydantic model
class LinkedInRequest(BaseModel):
    linkedin_url: str
    email: str

def scrape_linkedin_profile(url):
    log.info(f"Starting to scrape LinkedIn profile: {url}")
    
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64)")
    # Uncomment for production
    # options.add_argument("--headless")
    
    log.info("Initializing Chrome driver")
    driver = webdriver.Chrome(options=options)
    
    try:
        # Log into LinkedIn
        log.info("Navigating to LinkedIn login page")
        driver.get('https://www.linkedin.com/login')
        WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.ID, "username")))
        log.info("LinkedIn login page loaded")

        log.info("Entering login credentials")
        email = driver.find_element(By.ID, 'username')
        email.send_keys(os.getenv('EMAIL'))
        
        password = driver.find_element(By.ID, 'password')
        password.send_keys(os.getenv('PASSWORD'))
        password.submit()
        log.info("Login credentials submitted")
        
        log.info("Waiting for successful login (feed page)")
        WebDriverWait(driver, 30).until(EC.url_contains('feed'))
        log.info("Successfully logged in to LinkedIn")
        
        # Navigate to profile
        log.info(f"Navigating to target profile: {url}")
        driver.get(url)
        log.info("Waiting for profile page to load")
        time.sleep(5)  # Allow dynamic content to load
        
        # Parse page source
        log.info("Getting page source")
        page_source = driver.page_source
        log.info(f"Page source obtained, length: {len(page_source)}")
        
        log.info("Parsing HTML with BeautifulSoup")
        soup = BeautifulSoup(page_source, 'lxml')

        # Log page title for verification
        title = soup.find('title')
        log.info(f"Page title: {title.get_text() if title else 'No title found'}")
        
        # Find the main profile container
        log.info("Finding main profile container")
        profile = soup.find('main', {'class': 'scaffold-layout__main'})
        if not profile:
            log.warning("Main profile container not found, falling back to full page")
            profile = soup

        # Find all profile sections
        log.info("Finding all profile sections")
        sections = profile.find_all('section', {'class': 'artdeco-card'})
        log.info(f"Found {len(sections)} profile sections")

        # Extract name and headline
        log.info("Extracting name")
        name_element = profile.find('h1', {'class': re.compile('text-heading-xlarge')})
        name = name_element.get_text(strip=True) if name_element else "Not found"
        log.info(f"Name extracted: {name}")

        log.info("Extracting headline")
        headline_element = profile.find('div', {'class': re.compile('text-body-medium')})
        headline = headline_element.get_text(strip=True) if headline_element else "Not found"
        log.info(f"Headline extracted: {headline}")

        # Process each section to extract relevant information
        about = "Not found"
        experiences = []
        education = []
        skills = []
        activities = []

        for idx, section in enumerate(sections):
            section_text = section.get_text(strip=True)
            log.info(f"Processing section {idx+1}, length: {len(section_text)}")
            
            # Check for About section
            if "About" in section_text[:50]:  # Check beginning of section for heading
                log.info("Found About section")
                about_content = section.find('div', {'class': re.compile('display-flex.*white-space-pre-wrap')})
                if about_content:
                    about = about_content.get_text(strip=True)
                    log.info(f"About section extracted, length: {len(about)}")
                else:
                    # Fallback method to extract about text
                    about_paras = section.find_all('p')
                    if about_paras:
                        about = " ".join([p.get_text(strip=True) for p in about_paras])
                        log.info(f"About section extracted from paragraphs, length: {len(about)}")
            
            # Check for Experience section
            if "Experience" in section_text[:50]:
                log.info("Found Experience section")
                experience_items = section.find_all('li') or section.find_all('div', {'class': re.compile('pvs-entity')})
                
                for item in experience_items:
                    if not item.get_text(strip=True):  # Skip empty items
                        continue
                        
                    # Try different patterns to find job title, company, dates, etc.
                    title_element = item.find('span', {'class': re.compile('t-bold')}) or item.find('span', {'class': re.compile('t-16')})
                    company_element = item.find('span', {'class': re.compile('t-14.*t-normal.*t-black--light')})
                    date_element = item.find('span', {'class': re.compile('t-14.*t-normal.*date-range')})
                    desc_element = item.find('div', {'class': re.compile('inline-show-more-text')})
                    
                    title = title_element.get_text(strip=True) if title_element else "Not specified"
                    company = company_element.get_text(strip=True) if company_element else "Not specified"
                    date_range = date_element.get_text(strip=True) if date_element else "Not specified"
                    description = desc_element.get_text(strip=True) if desc_element else "Not specified"
                    
                    log.info(f"Experience extracted: {title} at {company}")
                    exp = {
                        "Title": title,
                        "Company": company,
                        "Duration": date_range,
                        "Description": description
                    }
                    experiences.append(exp)
            
            # Check for Education section
            if "Education" in section_text[:50]:
                log.info("Found Education section")
                education_items = section.find_all('li') or section.find_all('div', {'class': re.compile('pvs-entity')})
                
                for item in education_items:
                    if not item.get_text(strip=True):  # Skip empty items
                        continue
                        
                    school_element = item.find('span', {'class': re.compile('t-bold')}) or item.find('span', {'class': re.compile('t-16')})
                    degree_element = item.find('span', {'class': re.compile('t-14.*education-item')}) or item.find('span', {'class': re.compile('t-14.*t-normal')})
                    date_element = item.find('span', {'class': re.compile('t-14.*date-range')})
                    
                    school = school_element.get_text(strip=True) if school_element else "Not specified"
                    degree = degree_element.get_text(strip=True) if degree_element else "Not specified"
                    years = date_element.get_text(strip=True) if date_element else "Not specified"
                    
                    log.info(f"Education extracted: {degree} at {school}")
                    edu = {
                        "School": school,
                        "Degree": degree,
                        "Years": years
                    }
                    education.append(edu)
            
            # Check for Skills section
            if "Skills" in section_text[:50]:
                log.info("Found Skills section")
                skill_items = section.find_all('span', {'class': re.compile('t-bold')})
                
                for item in skill_items:
                    if not item.get_text(strip=True):  # Skip empty items
                        continue
                        
                    skill = item.get_text(strip=True)
                    if len(skill) < 50:  # Likely a skill name, not a container
                        log.info(f"Skill extracted: {skill}")
                        skills.append(skill)
            
            # Check for Activities section
            if "Activity" in section_text[:50] or "Articles" in section_text[:50]:
                log.info("Found Activities/Articles section")
                activity_items = section.find_all('span', {'class': re.compile('t-bold')})
                
                for item in activity_items:
                    if not item.get_text(strip=True):  # Skip empty items
                        continue
                        
                    activity = item.get_text(strip=True)
                    if "View" not in activity and "See all" not in activity and len(activity) < 100:
                        log.info(f"Activity extracted: {activity}")
                        activities.append(activity)

        log.info("Compiling all extracted data")
        extracted_data = {
            "Name": name,
            "Headline": headline,
            "About": about,
            "Experience": experiences,
            "Education": education,
            "Skills": skills,
            "Activities": activities
        }

        # Log the entire extracted data
        log.info("Profile data extraction complete")
        log.info(f"Extracted data summary: {json.dumps({k: (v if not isinstance(v, list) else f'{len(v)} items') for k, v in extracted_data.items()})}")
        
        # Save a copy of the raw data for inspection
        with open(f"profile_data_{int(time.time())}.json", "w") as f:
            json.dump(extracted_data, f, indent=2)
            log.info(f"Saved profile data to file")

        driver.quit()
        log.info("Chrome driver closed")
        return extracted_data

    except TimeoutException:
        log.error("Timeout occurred while loading LinkedIn page")
        driver.quit()
        raise HTTPException(status_code=500, detail="Timeout occurred while loading LinkedIn page.")
    except Exception as e:
        log.error(f"Error during scraping: {str(e)}", exc_info=True)
        driver.quit()
        raise HTTPException(status_code=500, detail=str(e))

def process_with_openai(profile_data):
    log.info("Starting OpenAI processing of profile data")
    prompt = f"""
    Based on the following LinkedIn profile data, extract structured investment-related details. Make logical inferences where information is not explicitly stated but can be reasonably deduced from their experience, skills, and background.

    ### LinkedIn Profile Data:
    {json.dumps(profile_data, indent=2)}

    ### Extraction Guidelines:
    - Investor Type: Infer from experience (VC, Angel, PE, etc.)
    - Investment Experience: Extract years or use company tenures
    - Investment Focus Areas: Infer from work history, skills, interests
    - Geographical Preferences: Look for regions mentioned in experience
    - Startup Stages: Analyze language used in experience and about section
    - Business Models: Identify patterns in companies they've worked with
    - For monetary values (check sizes, MRR, etc.): Extract if specified, otherwise use "Not specified"
    - Technology areas: Infer from skills, experience, and interests

    ### Extract and categorize into the following format:
    {{
        "investor_type": ["e.g., Venture Capitalist, Angel Investor, Private Equity, etc."],
        "investment_experience": "years of experience or relevant background",
        "investment_focus_areas": ["list of industries they are interested in"],
        "primary_impact_areas": ["main social or environmental impact areas if mentioned"],
        "geographical_preferences": ["regions or countries they prefer to invest in"],
        "startup_stages": ["e.g., Seed, Series A, Series B"],
        "business_models": ["e.g., B2B, B2C, SaaS"],
        "target_roi": "target return on investment (numeric value if mentioned)",
        "exit_horizon": "preferred exit timeline in years",
        "check_size_min": "minimum check size in USD",
        "check_size_max": "maximum check size in USD",
        "preferred_ownership": "preferred ownership percentage",
        "revenue_milestones": "key revenue milestones they look for",
        "monthly_recurring_revenue": "minimum MRR they expect (in USD)",
        "tam": "total addressable market size they prefer (in USD)",
        "sam": "serviceable addressable market size they prefer (in USD)",
        "som": "serviceable obtainable market size they prefer (in USD)",
        "traction_revenue_market": "description of traction, revenue, or market metrics they value",
        "technology_scalability": ["list of tech scalability factors they consider"]
    }}

    Important:
    - If information is not explicitly available, make logical inferences based on their background
    - For fields where no inference can be made with confidence, use "Not specified"
    - If you see terms like "pre-seed", "seed", "Series A", "early-stage", etc. in their profile, include them in startup_stages
    - Look for industries mentioned in their experience and include them in investment_focus_areas
    - Look for technology areas mentioned in skills or experience and include in technology_scalability
    """

    log.info("Sending request to OpenAI API")
    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o",  # Consider using a more capable model if available
            messages=[
                {"role": "system", "content": "You are an expert at extracting investment patterns from professional profiles. Make reasonable inferences from profile data when explicit statements aren't available."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,  # Slightly higher temperature for reasonable inferences
        )
        
        log.info("Received response from OpenAI API")
        # Process the response
        content = response.choices[0].message.content
        log.info(f"Raw response content (first 100 chars): {content[:100]}...")
        
        # Save the raw response for inspection
        with open(f"openai_response_{int(time.time())}.txt", "w") as f:
            f.write(content)
            log.info("Saved raw OpenAI response to file")
        
        # Extract JSON from response
        json_pattern = r'```(?:json)?(.*?)```'
        json_match = re.search(json_pattern, content, re.DOTALL)
        
        if json_match:
            log.info("Found JSON in code block format")
            content = json_match.group(1).strip()
        
        try:
            parsed_data = json.loads(content)
            log.info("Successfully parsed JSON response")
            # Save the parsed data for inspection
            with open(f"parsed_data_{int(time.time())}.json", "w") as f:
                json.dump(parsed_data, f, indent=2)
                log.info("Saved parsed data to file")
            return parsed_data
        except json.JSONDecodeError as e:
            log.warning(f"JSON parse error: {str(e)}, trying alternative extraction")
            # If we still can't parse the JSON, try to extract it from the text
            json_pattern = r'{.*}'
            json_match = re.search(json_pattern, content, re.DOTALL)
            
            if json_match:
                log.info("Found JSON using pattern matching")
                try:
                    parsed_data = json.loads(json_match.group(0))
                    log.info("Successfully parsed JSON from pattern match")
                    # Save the parsed data for inspection
                    with open(f"parsed_data_alternative_{int(time.time())}.json", "w") as f:
                        json.dump(parsed_data, f, indent=2)
                        log.info("Saved alternatively parsed data to file")
                    return parsed_data
                except json.JSONDecodeError as e2:
                    log.error(f"Alternative JSON parsing failed: {str(e2)}")
                    raise HTTPException(status_code=500, detail=f"Could not parse response as JSON: {e2}")
            else:
                log.error("No JSON pattern found in response")
                raise HTTPException(status_code=500, detail=f"Could not parse response as JSON: {content}")
    
    except Exception as e:
        log.error(f"OpenAI API error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"OpenAI API error: {str(e)}")

def clean_numeric(value, is_int=False):
    """Ensures numbers are correctly parsed, and replaces None values with 0.0 (float) or 0 (int)."""
    if value is None:  
        return 0.0 if not is_int else 0  # ✅ Ensure None is replaced with 0.0 (float) or 0 (int)
    
    if isinstance(value, (int, float)):
        return float(value) if not is_int else int(value)
    
    if isinstance(value, str):
        value = value.replace("$", "").replace(",", "").strip()
        if value.replace(".", "", 1).isdigit():  # Allow decimal numbers
            return float(value) if not is_int else int(float(value))

    return 0.0 if not is_int else 0  # ✅ Default to 0.0 for float fields

def clean_investor_data(investor_data):
    """Converts lists to strings and ensures proper numeric values."""
    return {
        "investor_type": ", ".join(investor_data.get("investor_type", [])) if isinstance(investor_data.get("investor_type"), list) else investor_data.get("investor_type", ""),
        "investment_experience": investor_data.get("investment_experience", ""),
        "investment_focus_areas": investor_data.get("investment_focus_areas", []),
        "primary_impact_areas": ", ".join(investor_data.get("primary_impact_areas", [])) if isinstance(investor_data.get("primary_impact_areas"), list) else investor_data.get("primary_impact_areas", ""),
        "geographical_preferences": investor_data.get("geographical_preferences", []),
        "startup_stages": investor_data.get("startup_stages", []),
        "business_models": investor_data.get("business_models", []),
        "target_roi": clean_numeric(investor_data.get("target_roi")),  # ✅ Now always a valid float (0.0 if None)
        "exit_horizon": clean_numeric(investor_data.get("exit_horizon"), is_int=True),
        "check_size_min": clean_numeric(investor_data.get("check_size_min"), is_int=True),
        "check_size_max": clean_numeric(investor_data.get("check_size_max"), is_int=True),
        "preferred_ownership": clean_numeric(investor_data.get("preferred_ownership")),  # ✅ Now always a valid float (0.0 if None)
        "revenue_milestones": investor_data.get("revenue_milestones", ""),
        "monthly_recurring_revenue": clean_numeric(investor_data.get("monthly_recurring_revenue"), is_int=True),
        "tam": clean_numeric(investor_data.get("tam"), is_int=True),
        "sam": clean_numeric(investor_data.get("sam"), is_int=True),
        "som": clean_numeric(investor_data.get("som"), is_int=True),
        "traction_revenue_market": investor_data.get("traction_revenue_market", ""),
        "technology_scalability": investor_data.get("technology_scalability", []),
    }

@router.post("/scrape-investor")
def scrape_investor(data: LinkedInRequest):
    log.info(f"Received scrape request for URL: {data.linkedin_url}")

    try:
        email = data.email  # Extract email from request
        log.info(f"Using provided email: {email}")

        log.info("Starting LinkedIn profile scraping")
        scraped_data = scrape_linkedin_profile(data.linkedin_url)
        log.info("LinkedIn scraping completed successfully")

        log.info("Starting OpenAI processing")
        raw_investor_data = process_with_openai(scraped_data)
        log.info("OpenAI processing completed successfully")

        investor_data = clean_investor_data(raw_investor_data)

        # Ensure email is included in investor data
        investor_data["email"] = email

        log.info("Connecting to database")
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                log.info("Checking primary key column name")
                cursor.execute("""
                    SELECT c.column_name 
                    FROM information_schema.table_constraints tc 
                    JOIN information_schema.constraint_column_usage AS ccu USING (constraint_schema, constraint_name) 
                    JOIN information_schema.columns AS c ON c.table_schema = tc.constraint_schema 
                      AND tc.table_name = c.table_name AND ccu.column_name = c.column_name 
                    WHERE constraint_type = 'PRIMARY KEY' AND tc.table_name = 'investor_profiles';
                """)
                
                result = cursor.fetchone()
                primary_key_column = result['column_name'] if result else 'investor_id'  # Default fallback
                log.info(f"Primary key column name: {primary_key_column}")

                log.info("Preparing SQL insert")
                insert_query = f"""
                INSERT INTO investor_profiles (
                    email, investor_type, investment_experience, investment_focus_areas, primary_impact_areas,
                    geographical_preferences, startup_stages, business_models, target_roi, exit_horizon, 
                    check_size_min, check_size_max, preferred_ownership, revenue_milestones, 
                    monthly_recurring_revenue, tam, som, sam, traction_revenue_market, technology_scalability
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING {primary_key_column};
                """

                log.info("Processing values for database insertion")
                values = (
                    email,  # Email from request
                    investor_data.get("investor_type"),
                    investor_data.get("investment_experience"),
                    investor_data.get("investment_focus_areas"),
                    investor_data.get("primary_impact_areas"),
                    investor_data.get("geographical_preferences"),
                    investor_data.get("startup_stages"),
                    investor_data.get("business_models"),
                    investor_data.get("target_roi"),
                    investor_data.get("exit_horizon"),
                    investor_data.get("check_size_min"),
                    investor_data.get("check_size_max"),
                    investor_data.get("preferred_ownership"),
                    investor_data.get("revenue_milestones"),
                    investor_data.get("monthly_recurring_revenue"),
                    investor_data.get("tam"),
                    investor_data.get("som"),
                    investor_data.get("sam"),
                    investor_data.get("traction_revenue_market"),
                    investor_data.get("technology_scalability"),
                )

                log.info("Executing database insert")
                cursor.execute(insert_query, values)
                result = cursor.fetchone()
                investor_id = result[primary_key_column]
                conn.commit()
                log.info(f"Database insert successful, got investor_id: {investor_id}")

        log.info("Scrape-investor endpoint completed successfully")
        return {"investor_id": investor_id, "email": email, "investor_data": investor_data}

    except Exception as e:
        log.error(f"Error in scrape-investor endpoint: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
    
    
@router.get("/get_investor/")
def get_investor_by_email(email: str):
    query = """
    SELECT id, investor_type, investment_experience, investment_focus_areas,
           geographical_preferences, startup_stages, target_roi, check_size_min,
           check_size_max, pitch_deck_url
    FROM investor_profiles
    WHERE email = %s;
    """

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            try:
                cursor.execute(query, (email,))
                investor = cursor.fetchone()
                if not investor:
                    raise HTTPException(status_code=404, detail="Investor not found")
                
                return {
                    "investor": {
                        "id": investor[0],
                        "investor_type": investor[1],
                        "investment_experience": investor[2],
                        "investment_focus_areas": investor[3],
                        "geographical_preferences": investor[4],
                        "startup_stages": investor[5],
                        "target_roi": investor[6],
                        "check_size_min": investor[7],
                        "check_size_max": investor[8],
                        "pitch_deck_url": investor[9]
                    }
                }
            except psycopg2.Error as e:
                raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
            
# =====linkedin_profile_url====
@router.post("/linkedin_profile_url/")
async def update_linkedin_profile_url(
    profile_url: Optional[str] = Body(None, embed=True)
):
    """Store or update the LinkedIn profile URL (No Email Needed)."""

    if not profile_url or profile_url.strip() == "":
        raise HTTPException(status_code=400, detail="LinkedIn profile URL is required.")

    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                # ? Ensure table exists
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS Linkedin_login_url (
                    id SERIAL PRIMARY KEY,
                    linkedin_profile_url TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """)

                # ? Insert new LinkedIn profile URL and get the inserted ID
                cursor.execute(
                    "INSERT INTO Linkedin_login_url (linkedin_profile_url, created_at) VALUES (%s, %s) RETURNING id",
                    (profile_url, datetime.utcnow())
                )
                inserted_id = cursor.fetchone()["id"]

                conn.commit()
                return {
                    "message": "LinkedIn profile URL stored successfully.",
                    "id": inserted_id,
                    "profile_url": profile_url
                }

    except psycopg2.Error as e:
        logger.error(f"? Database Error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Database Error: Unable to store LinkedIn profile URL.")