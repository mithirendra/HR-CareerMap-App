from flask import Flask, render_template, request, jsonify, session, redirect
from dotenv import load_dotenv
from werkzeug.utils import secure_filename
from engine.cv_parser import extract_text
from engine.cv_analyser import analyse_cv
from engine.recommender import recommend
from engine.claude_client import parse_cv_with_claude, synthesise_profile, generate_recommendations
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from io import BytesIO
import os
import json
import sqlite3
from datetime import datetime

load_dotenv()

def init_db():
    conn = sqlite3.connect('talent_pool.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            phone TEXT,
            top_role TEXT,
            recommended_role TEXT,
            match_pct TEXT,
            industry TEXT,
            qualification TEXT,
            cv_file_path TEXT,
            submission_date TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

app = Flask(__name__)
app.secret_key = 'careermap-secret-key'
app.config['SESSION_TYPE'] = 'filesystem'
app.config['SESSION_PERMANENT'] = True


# Home route
@app.route('/')
def index():
    return render_template('index.html')


# Upload page route
@app.route('/upload')
def upload():
    session.pop('cv_data', None)
    session.pop('cv_text_path', None)
    session.pop('used_ai', None)
    session.pop('profile', None)
    return render_template('upload.html', show_steps=True, step=1)


# Route — receives CV file, extracts text, stores in session
@app.route('/parse-cv', methods=['POST'])
def parse_cv():

    if 'cv' not in request.files:
        return jsonify({'success': False, 'error': 'No file uploaded'})

    file = request.files['cv']
    filename = secure_filename(file.filename)
    ext = filename.rsplit('.', 1)[-1].lower()

    temp_path = os.path.join('static', 'uploads', filename)
    os.makedirs(os.path.join('static', 'uploads'), exist_ok=True)
    file.save(temp_path)

    cv_text = extract_text(temp_path, ext)

    text_path = os.path.join('static', 'uploads', 'cv_text.txt')
    with open(text_path, 'w', encoding='utf-8') as f:
        f.write(cv_text)

    session['cv_text_path'] = text_path

    use_ai = request.form.get('use_ai') == 'true'

    if use_ai:
        cv_data = parse_cv_with_claude(cv_text)
    else:
        cv_data = analyse_cv(cv_text)

    session['cv_data'] = cv_data
    session['used_ai'] = use_ai

    return jsonify({'success': True, 'cv_data': cv_data, 'used_ai': use_ai})


# Questions page route
@app.route('/questions')
def questions():
    return render_template('questions.html', show_steps=True, step=2)


# Route — receives question answers, stores in session
@app.route('/submit-questions', methods=['POST'])
def submit_questions():
    answers = request.get_json()
    
    # Store in session
    session['answers'] = answers
    session.modified = True
    
    # Also save to temp file as backup
    import json
    answers_path = os.path.join('static', 'uploads', 'answers.json')
    with open(answers_path, 'w', encoding='utf-8') as f:
        json.dump(answers, f)
    session['answers_path'] = answers_path

    use_ai = session.get('used_ai', False)
    if use_ai:
        cv_data = session.get('cv_data', {})
        if cv_data:
            profile = synthesise_profile(cv_data, answers)
            session['profile'] = profile
            session.modified = True

    return jsonify({'success': True})


# Results page route
@app.route('/results')
def results():
    cv_data = session.get('cv_data', {})
    answers = session.get('answers', {})
    if not answers:
        answers_path = session.get('answers_path', '')
        if answers_path and os.path.exists(answers_path):
            with open(answers_path, 'r') as f:
                answers = json.load(f)

    if not cv_data or not answers:
        return redirect('/upload')

    use_ai = session.get('used_ai', False)
    if use_ai and session.get('profile'):
        profile = session.get('profile')
        recommendations = generate_recommendations(profile, cv_data, answers)
    else:
        recommendations = recommend(cv_data, answers)

    with open('data/opportunities.json', 'r') as f:
        opportunities = json.load(f)

    return render_template('results.html', cv_data=cv_data, answers=answers, recommendations=recommendations, opportunities=opportunities, show_steps=True, step=3)


# Talent pool submission route
@app.route('/submit-talent', methods=['POST'])
def submit_talent():
    data = request.get_json()
    answers = session.get('answers', {})
    cv_text_path = session.get('cv_text_path', '')

    conn = sqlite3.connect('talent_pool.db')
    c = conn.cursor()
    c.execute('''
        INSERT INTO candidates (name, email, phone, top_role, recommended_role, match_pct, industry, qualification, cv_file_path, submission_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        data.get('name'),
        data.get('email'),
        data.get('phone'),
        answers.get('target_roles', ''),
        data.get('recommended_role', ''),
        data.get('match_pct', ''),
        answers.get('industry', ''),
        answers.get('qualification', ''),
        cv_text_path,
        datetime.now().strftime('%Y-%m-%d %H:%M')
    ))
    conn.commit()
    conn.close()

    return jsonify({'success': True})


# HR Admin view — shows all talent pool submissions
@app.route('/admin')
def admin():
    if not session.get('admin'):
        return redirect('/admin/login')
    conn = sqlite3.connect('talent_pool.db')
    c = conn.cursor()
    c.execute('SELECT * FROM candidates ORDER BY submission_date DESC')
    candidates = c.fetchall()
    conn.close()
    return render_template('admin.html', candidates=candidates)

# Admin login route
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        password = request.form.get('password')
        if password == os.getenv('ADMIN_PASSWORD'):
            session['admin'] = True
            return redirect('/admin')
        else:
            return render_template('admin_login.html', error='Incorrect password')
    return render_template('admin_login.html', error=None)

# Admin logout route
@app.route('/admin/logout')
def admin_logout():
    session.pop('admin', None)
    return redirect('/admin/login')

# PDF export route
@app.route('/export-pdf')
def export_pdf():
    cv_data = session.get('cv_data', {})
    answers = session.get('answers', {})

    if not cv_data or not answers:
        return redirect('/upload')

    use_ai = session.get('used_ai', False)
    if use_ai and session.get('profile'):
        profile = session.get('profile')
        recommendations = generate_recommendations(profile, cv_data, answers)
    else:
        recommendations = recommend(cv_data, answers)

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=20*mm, leftMargin=20*mm,
                            topMargin=20*mm, bottomMargin=20*mm)

    orange = colors.HexColor('#f49052')
    black = colors.HexColor('#000000')
    grey = colors.HexColor('#505050')
    border_color = colors.HexColor('#f0d9cc')

    title_style = ParagraphStyle('title', fontSize=26, textColor=black, fontName='Helvetica-Bold', spaceAfter=14)
    sub_style = ParagraphStyle('sub', fontSize=9, textColor=orange, fontName='Helvetica-Bold', spaceAfter=8, leading=12)
    tagline_style = ParagraphStyle('tagline', fontSize=10, textColor=grey, fontName='Helvetica', spaceAfter=16)
    section_style = ParagraphStyle('section', fontSize=13, textColor=black, fontName='Helvetica-Bold', spaceAfter=10, spaceBefore=16)
    field_label_style = ParagraphStyle('fl', fontSize=8, textColor=grey, fontName='Helvetica-Bold', spaceAfter=1)
    field_value_style = ParagraphStyle('fv', fontSize=11, textColor=black, fontName='Helvetica', spaceAfter=10)
    badge_style = ParagraphStyle('badge', fontSize=9, textColor=orange, fontName='Helvetica-Bold', spaceAfter=2)
    path_title_style = ParagraphStyle('pt', fontSize=13, textColor=black, fontName='Helvetica-Bold', spaceAfter=2)
    path_meta_style = ParagraphStyle('pm', fontSize=10, textColor=grey, fontName='Helvetica', spaceAfter=2)
    path_salary_style = ParagraphStyle('ps', fontSize=10, textColor=orange, fontName='Helvetica-Bold', spaceAfter=12)
    rm_label_style = ParagraphStyle('rl', fontSize=8, textColor=orange, fontName='Helvetica-Bold', spaceAfter=1)
    rm_title_style = ParagraphStyle('rt', fontSize=11, textColor=black, fontName='Helvetica-Bold', spaceAfter=2)
    rm_desc_style = ParagraphStyle('rd', fontSize=10, textColor=grey, fontName='Helvetica', spaceAfter=10)
    gap_name_style = ParagraphStyle('gn', fontSize=10, textColor=black, fontName='Helvetica-Bold', spaceAfter=1)
    gap_meta_style = ParagraphStyle('gm', fontSize=9, textColor=grey, fontName='Helvetica', spaceAfter=8)
    footer_style = ParagraphStyle('footer', fontSize=8, textColor=grey, fontName='Helvetica', alignment=TA_CENTER)

    def clean(text):
        if not text:
            return '—'
        return str(text).replace('&', 'and')

    def add_field(label, value):
        story.append(Paragraph(label.upper(), field_label_style))
        story.append(Paragraph(clean(value), field_value_style))

    story = []

    # HEADER
    story.append(Paragraph('CareerMap', title_style))
    story.append(Paragraph('BY MITMA CONSULTING', sub_style))
    story.append(Paragraph('AI-powered Career Recommendations for Young Talent', tagline_style))
    story.append(HRFlowable(width='100%', thickness=2, color=orange, spaceAfter=16))

    # CANDIDATE PROFILE
    story.append(Paragraph('Candidate Profile', section_style))
    story.append(HRFlowable(width='100%', thickness=0.5, color=border_color, spaceAfter=12))

    add_field('Name', cv_data.get('name'))

    # CAREER RECOMMENDATIONS
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width='100%', thickness=0.5, color=border_color))
    story.append(Paragraph('Career Path Recommendations', section_style))
    story.append(HRFlowable(width='100%', thickness=0.5, color=border_color, spaceAfter=12))

    for rec in recommendations:
        story.append(Paragraph(clean(rec['label']), badge_style))
        story.append(Paragraph(clean(rec['title']), path_title_style))
        story.append(Paragraph(f"{clean(rec['department'])} · {rec['match_pct']}% match · {clean(rec['time_to_qualify'])}", path_meta_style))
        story.append(Paragraph(f"Salary: {clean(rec['salary'])} · Demand: {clean(rec['demand'])} · Outlook: {clean(rec['outlook'])}", path_salary_style))

    # DEVELOPMENT ROADMAP
    story.append(HRFlowable(width='100%', thickness=0.5, color=border_color))
    story.append(Paragraph(f"Development Roadmap — {clean(recommendations[0]['title'])}", section_style))
    story.append(HRFlowable(width='100%', thickness=0.5, color=border_color, spaceAfter=12))

    for step in recommendations[0]['roadmap']:
        story.append(Paragraph(clean(step['label']), rm_label_style))
        story.append(Paragraph(clean(step['title']), rm_title_style))
        story.append(Paragraph(clean(step['desc']), rm_desc_style))

    # SKILLS GAP
    story.append(HRFlowable(width='100%', thickness=0.5, color=border_color))
    story.append(Paragraph(f"Skills Gap Analysis — {clean(recommendations[0]['title'])}", section_style))
    story.append(HRFlowable(width='100%', thickness=0.5, color=border_color, spaceAfter=12))

    for gap in recommendations[0]['skills_gap']:
        story.append(Paragraph(clean(gap['name']), gap_name_style))
        story.append(Paragraph(f"{clean(gap['level'])} · {gap['pct']}% · {clean(gap['action'])}", gap_meta_style))

    # FOOTER
    story.append(Spacer(1, 20))
    story.append(HRFlowable(width='100%', thickness=0.5, color=border_color, spaceAfter=8))
    story.append(Paragraph('Generated by Mitma CareerMap Version 1 · Copyright 2026 Mitma Consulting', footer_style))

    doc.build(story)
    buffer.seek(0)

    from flask import Response
    return Response(buffer, mimetype='application/pdf', headers={
        'Content-Disposition': 'attachment; filename=careermap_report.pdf'
    })

if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)