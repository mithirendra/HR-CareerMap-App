# cv_analyser.py — Extracts structured data from raw CV text
# Uses keyword matching — Claude API replaces this later

def analyse_cv(cv_text):
    """
    Takes raw CV text and returns structured dictionary.
    """

    lines = cv_text.split('\n')
    result = {
        'name': '',
        'education': [],
        'skills': [],
        'experience': [],
        'certifications': [],
        'awards': []
    }

    # --- Name — assume first non-empty line ---
    for line in lines:
        if line.strip():
            result['name'] = line.strip()
            break

    # --- Education keywords ---
    edu_keywords = [
        'bachelor', 'master', 'degree', 'diploma', 'university',
        'college', 'phd', 'mba', 'institute', 'faculty'
    ]

    for line in lines:
        if any(word in line.lower() for word in edu_keywords):
            if line.strip() not in result['education']:
                result['education'].append(line.strip())

    # --- Skills list to match against ---
    skills_list = [
        'python', 'excel', 'powerpoint', 'word', 'sql', 'tableau',
        'power bi', 'communication', 'leadership', 'teamwork',
        'recruitment', 'hris', 'payroll', 'training', 'coaching',
        'data analysis', 'project management', 'microsoft office',
        'human resources', 'employee relations', 'performance management',
        'java', 'javascript', 'html', 'css', 'react', 'node',
        'accounting', 'finance', 'budgeting', 'forecasting',
        'marketing', 'sales', 'customer service', 'negotiation'
    ]

    cv_lower = cv_text.lower()
    for skill in skills_list:
        if skill in cv_lower:
            result['skills'].append(skill.title())

    # --- Experience keywords ---
    exp_keywords = [
        'intern', 'internship', 'worked', 'experience', 'position',
        'role', 'responsible', 'managed', 'led', 'developed',
        'executive', 'officer', 'manager', 'coordinator', 'analyst'
    ]

    for line in lines:
        if any(word in line.lower() for word in exp_keywords):
            if line.strip() not in result['experience']:
                result['experience'].append(line.strip())

    # --- Certification keywords ---
    cert_keywords = [
        'certified', 'certification', 'certificate', 'licensed',
        'accredited', 'professional certificate', 'coursera',
        'udemy', 'shrm', 'cipd', 'pmp', 'prince2', 'aws', 'google'
    ]

    for line in lines:
        if any(word in line.lower() for word in cert_keywords):
            if line.strip() not in result['certifications']:
                result['certifications'].append(line.strip())

    # --- Awards keywords ---
    award_keywords = [
        'award', 'awarded', 'winner', 'won', 'prize', 'recognition',
        'achievement', 'honour', 'honor', 'best', 'top', 'excellence',
        'scholarship', 'dean', 'distinction', 'merit'
    ]

    for line in lines:
        if any(word in line.lower() for word in award_keywords):
            if line.strip() not in result['awards']:
                result['awards'].append(line.strip())

    return result