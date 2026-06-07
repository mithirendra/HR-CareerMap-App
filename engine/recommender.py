# recommender.py — Rule-based career path recommender
# Takes CV data and question answers, returns 3 career path recommendations
# Claude API replaces this logic later

def recommend(cv_data, answers):
    """
    Takes cv_data dict and answers dict.
    Returns list of 3 recommended career paths.
    """

    # --- Role library — static for now, JSON file later ---
    roles = [
        {
            'title': 'HR Business Partner',
            'department': 'People & Culture',
            'keywords': ['human resources', 'recruitment', 'employee relations', 'hris', 'performance management'],
            'industries': ['Human Resources', 'Banking & Finance', 'Consulting'],
            'salary': 'RM 6,000 – 9,500',
            'time_to_qualify': '2–3 years',
            'demand': 'High',
            'outlook': 'Growing',
            'roadmap': [
                {
                    'label': 'Starting Point',
                    'title': 'Graduate — People & Culture',
                    'desc': 'Foundation in HR from your CV and internship experience.'
                },
                {
                    'label': 'Year 1 — Build Foundations',
                    'title': 'Complete HRBP Foundations Programme',
                    'desc': '12-hr e-learning. Shadow a senior HRBP through one full business cycle.'
                },
                {
                    'label': 'Year 2 — Gain Exposure',
                    'title': 'Stretch Assignment in a Business Unit',
                    'desc': 'Lead one end-to-end recruitment cycle independently.'
                },
                {
                    'label': 'Year 3 — Target Role',
                    'title': 'HR Business Partner — Ready',
                    'desc': 'Apply for an HRBP role internally with full confidence.'
                }
            ],
            'skills_gap': [
                {'name': 'Business Partnering', 'level': 'Not yet', 'pct': 15, 'action': 'Priority gap'},
                {'name': 'Data & HR Analytics', 'level': 'Basic', 'pct': 30, 'action': 'Build now'},
                {'name': 'Stakeholder Management', 'level': 'Developing', 'pct': 45, 'action': 'Stretch role'},
                {'name': 'Recruitment', 'level': 'Solid', 'pct': 72, 'action': 'Strength ✓'},
                {'name': 'Employee Relations', 'level': 'Solid', 'pct': 68, 'action': 'Strength ✓'}
            ]
        },
        {
            'title': 'Talent Analyst',
            'department': 'Workforce Planning',
            'keywords': ['data analysis', 'excel', 'sql', 'tableau', 'power bi', 'human resources'],
            'industries': ['Human Resources', 'Banking & Finance', 'Technology', 'Consulting'],
            'salary': 'RM 5,000 – 8,000',
            'time_to_qualify': '3–4 years',
            'demand': 'High',
            'outlook': 'Growing fast',
            'roadmap': [
                {
                    'label': 'Starting Point',
                    'title': 'Graduate — Workforce Planning',
                    'desc': 'Foundation in data and HR from your CV.'
                },
                {
                    'label': 'Year 1 — Build Data Skills',
                    'title': 'Learn Power BI and HR Metrics',
                    'desc': 'Complete data analytics fundamentals. Build first HR dashboard.'
                },
                {
                    'label': 'Year 2 — Apply Skills',
                    'title': 'Support Workforce Planning Projects',
                    'desc': 'Contribute to headcount planning and attrition analysis.'
                },
                {
                    'label': 'Year 3–4 — Target Role',
                    'title': 'Talent Analyst — Ready',
                    'desc': 'Apply for Talent Analyst roles with a portfolio of HR dashboards.'
                }
            ],
            'skills_gap': [
                {'name': 'Advanced SQL', 'level': 'Not yet', 'pct': 10, 'action': 'Priority gap'},
                {'name': 'Power BI', 'level': 'Basic', 'pct': 25, 'action': 'Build now'},
                {'name': 'Workforce Planning', 'level': 'Not yet', 'pct': 20, 'action': 'Build now'},
                {'name': 'Data Analysis', 'level': 'Developing', 'pct': 50, 'action': 'Stretch role'},
                {'name': 'Excel', 'level': 'Solid', 'pct': 75, 'action': 'Strength ✓'}
            ]
        },
        {
            'title': 'L&D Coordinator',
            'department': 'Learning & Development',
            'keywords': ['training', 'coaching', 'communication', 'human resources', 'presentation'],
            'industries': ['Human Resources', 'Education', 'Consulting', 'Public Sector'],
            'salary': 'RM 4,500 – 7,000',
            'time_to_qualify': '1–2 years',
            'demand': 'Moderate',
            'outlook': 'Stable',
            'roadmap': [
                {
                    'label': 'Starting Point',
                    'title': 'Graduate — Learning & Development',
                    'desc': 'Foundation in communication and training from your CV.'
                },
                {
                    'label': 'Year 1 — Learn the Function',
                    'title': 'Support Training Delivery',
                    'desc': 'Assist in designing and delivering training programmes.'
                },
                {
                    'label': 'Year 1–2 — Target Role',
                    'title': 'L&D Coordinator — Ready',
                    'desc': 'Take ownership of a training programme end to end.'
                }
            ],
            'skills_gap': [
                {'name': 'Instructional Design', 'level': 'Not yet', 'pct': 20, 'action': 'Priority gap'},
                {'name': 'Facilitation', 'level': 'Basic', 'pct': 35, 'action': 'Build now'},
                {'name': 'Communication', 'level': 'Solid', 'pct': 70, 'action': 'Strength ✓'},
                {'name': 'Training Delivery', 'level': 'Developing', 'pct': 40, 'action': 'Build now'},
                {'name': 'Coaching', 'level': 'Basic', 'pct': 30, 'action': 'Build now'}
            ]
        },
        {
            'title': 'Marketing Executive',
            'department': 'Marketing & Communications',
            'keywords': ['marketing', 'communication', 'content', 'social media', 'creative'],
            'industries': ['Marketing & Communications', 'Technology', 'Banking & Finance'],
            'salary': 'RM 4,000 – 7,000',
            'time_to_qualify': '1–2 years',
            'demand': 'High',
            'outlook': 'Growing',
            'roadmap': [
                {
                    'label': 'Starting Point',
                    'title': 'Graduate — Marketing',
                    'desc': 'Foundation in communication and content creation.'
                },
                {
                    'label': 'Year 1 — Build Portfolio',
                    'title': 'Execute Digital Marketing Campaigns',
                    'desc': 'Run social media, email, and content campaigns.'
                },
                {
                    'label': 'Year 1–2 — Target Role',
                    'title': 'Marketing Executive — Ready',
                    'desc': 'Own a marketing channel or product campaign.'
                }
            ],
            'skills_gap': [
                {'name': 'Digital Marketing', 'level': 'Basic', 'pct': 30, 'action': 'Build now'},
                {'name': 'SEO & Analytics', 'level': 'Not yet', 'pct': 15, 'action': 'Priority gap'},
                {'name': 'Content Creation', 'level': 'Developing', 'pct': 50, 'action': 'Build now'},
                {'name': 'Communication', 'level': 'Solid', 'pct': 72, 'action': 'Strength ✓'},
                {'name': 'Copywriting', 'level': 'Basic', 'pct': 35, 'action': 'Build now'}
            ]
        },
        {
            'title': 'Business Analyst',
            'department': 'Strategy & Operations',
            'keywords': ['data analysis', 'excel', 'sql', 'problem solving', 'project management'],
            'industries': ['Consulting', 'Banking & Finance', 'Technology', 'Operations & Supply Chain'],
            'salary': 'RM 5,500 – 9,000',
            'time_to_qualify': '2–3 years',
            'demand': 'High',
            'outlook': 'Growing',
            'roadmap': [
                {
                    'label': 'Starting Point',
                    'title': 'Graduate — Strategy & Operations',
                    'desc': 'Foundation in analysis and problem solving.'
                },
                {
                    'label': 'Year 1 — Build Analytical Skills',
                    'title': 'Learn SQL and Data Visualisation',
                    'desc': 'Complete business analysis fundamentals. Work on process improvement projects.'
                },
                {
                    'label': 'Year 2–3 — Target Role',
                    'title': 'Business Analyst — Ready',
                    'desc': 'Lead a process improvement or system implementation project.'
                }
            ],
            'skills_gap': [
                {'name': 'SQL', 'level': 'Not yet', 'pct': 15, 'action': 'Priority gap'},
                {'name': 'Process Mapping', 'level': 'Basic', 'pct': 25, 'action': 'Build now'},
                {'name': 'Data Analysis', 'level': 'Developing', 'pct': 45, 'action': 'Build now'},
                {'name': 'Excel', 'level': 'Solid', 'pct': 70, 'action': 'Strength ✓'},
                {'name': 'Problem Solving', 'level': 'Solid', 'pct': 65, 'action': 'Strength ✓'}
            ]
        }
    ]

    # --- Scoring logic ---
    cv_skills = [s.lower() for s in cv_data.get('skills', [])]
    industry = answers.get('industry', '')
    tasks = answers.get('tasks', [])
    values = answers.get('values', [])
    target_roles = answers.get('target_roles', '').lower()

    scored = []

    for role in roles:
        score = 0

        # Match CV skills against role keywords
        for keyword in role['keywords']:
            if keyword in cv_skills:
                score += 20

        # Match industry preference
        if industry in role['industries']:
            score += 15

        # Match target roles mentioned by user
        if role['title'].lower() in target_roles:
            score += 25

        # Cap score at 95
        score = min(score, 95)

        # Minimum score of 40 so all roles show something
        score = max(score, 40)

        scored.append({'role': role, 'score': score})

    # Sort by score descending
    scored.sort(key=lambda x: x['score'], reverse=True)

    # Return top 3
    top3 = scored[:3]

    recommendations = []
    labels = ['Best Match', 'Stretch Goal', 'Alternative']

    for i, item in enumerate(top3):
        recommendations.append({
            'label': labels[i],
            'title': item['role']['title'],
            'department': item['role']['department'],
            'match_pct': item['score'],
            'salary': item['role']['salary'],
            'time_to_qualify': item['role']['time_to_qualify'],
            'demand': item['role']['demand'],
            'outlook': item['role']['outlook'],
            'roadmap': item['role']['roadmap'],
            'skills_gap': item['role']['skills_gap']
        })

    return recommendations