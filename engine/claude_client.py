# claude_client.py — Anthropic Claude API
# Handles all 3 API calls for CareerMap

import anthropic
import json
import os
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))

# ============================================
# CALL 1 — Parse CV text into structured data
# ============================================

def parse_cv_with_claude(cv_text):
    """
    Sends raw CV text to Claude.
    Returns structured dictionary with name, education,
    skills, experience, certifications, awards.
    """

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        messages=[
            {
                "role": "user",
                "content": f"""You are a CV parser. Extract structured information from this CV text.

Return ONLY a JSON object with these exact keys:
- name: full name of the candidate
- email: email address
- education: list of education entries
- skills: list of skills
- experience: list of work experience entries
- certifications: list of certifications
- awards: list of awards and achievements

CV TEXT:
{cv_text}

Return only the JSON object. No explanation. No markdown."""
            }
        ]
    )

    raw = response.content[0].text.strip()
    return json.loads(raw)


# ============================================
# CALL 2 — Synthesise CV data + answers
# ============================================

def synthesise_profile(cv_data, answers):
    """
    Takes CV data and question answers.
    Returns a synthesised candidate profile summary.
    """

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        messages=[
            {
                "role": "user",
                "content": f"""You are a career advisor. Synthesise this candidate profile.

CV DATA:
{json.dumps(cv_data, indent=2)}

QUESTION ANSWERS:
{json.dumps(answers, indent=2)}

Return ONLY a JSON object with these exact keys:
- summary: 2-3 sentence profile summary
- top_skills: list of top 5 skills
- career_interests: list of career interests
- work_style: preferred work style
- ambitions: short term and long term ambitions

Return only the JSON object. No explanation. No markdown."""
            }
        ]
    )

    raw = response.content[0].text.strip()
    return json.loads(raw)


# ============================================
# CALL 3 — Generate career recommendations
# ============================================

def generate_recommendations(profile, cv_data, answers):
    """
    Takes synthesised profile, CV data, and answers.
    Returns 3 career path recommendations.
    """

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        messages=[
            {
                "role": "user",
                "content": f"""You are a career advisor for young talent in Malaysia.

Based on this candidate profile, recommend 3 career paths.

CANDIDATE PROFILE:
{json.dumps(profile, indent=2)}

CV DATA:
{json.dumps(cv_data, indent=2)}

ANSWERS:
{json.dumps(answers, indent=2)}

Return ONLY a JSON array with exactly 3 objects. Each object must have:
- label: one of "Best Match", "Stretch Goal", "Alternative"
- title: job title
- department: department or function
- match_pct: integer between 60 and 95
- salary: salary range in RM per month
- time_to_qualify: estimated time e.g. "2-3 years"
- demand: "High", "Moderate", or "Low"
- outlook: one word e.g. "Growing"
- roadmap: list of 4 objects each with "label", "title", "desc"
- skills_gap: list of 5 objects each with "name", "level", "pct" (integer), "action"

Return only the JSON array. No explanation. No markdown."""
            }
        ]
    )

    raw = response.content[0].text.strip()
    return json.loads(raw)