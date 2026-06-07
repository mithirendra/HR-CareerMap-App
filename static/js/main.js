// main.js — CareerMap JavaScript

// ============================================
// CV UPLOAD PAGE
// ============================================

const uploadZone = document.getElementById('uploadZone');
const cvFile = document.getElementById('cvFile');
let selectedFile = null;

if (uploadZone && cvFile) {

  // Force reset on every page load
  uploadZone.style.display = 'block';
  document.getElementById('reviewSection').style.display = 'none';
  document.getElementById('analyseOptions').style.display = 'none !important';
  document.querySelector('.upload-zone-text').textContent = 'Drag and drop your CV here';
  document.querySelector('.upload-zone-formats').textContent = 'PDF or Word — max 5MB';
  selectedFile = null;

  uploadZone.addEventListener('click', function(e) {
    if (e.target.tagName === 'LABEL') return;
    cvFile.click();
  });

  uploadZone.addEventListener('dragover', function(e) {
    e.preventDefault();
    uploadZone.style.borderColor = '#f49052';
    uploadZone.style.background = '#ffece1';
  });

  uploadZone.addEventListener('dragleave', function() {
    uploadZone.style.borderColor = '#f0d9cc';
    uploadZone.style.background = '';
  });

  uploadZone.addEventListener('drop', function(e) {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    handleFile(file);
  });

  cvFile.addEventListener('change', function() {
    const file = cvFile.files[0];
    handleFile(file);
  });

  function handleFile(file) {
    if (!file) return;

    const allowed = [
      'application/pdf',
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    ];

    if (!allowed.includes(file.type)) {
      alert('Please upload a PDF or Word document.');
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      alert('File is too large. Maximum size is 5MB.');
      return;
    }

    selectedFile = file;
    document.querySelector('.upload-zone-text').textContent = file.name;
    document.querySelector('.upload-zone-formats').textContent = 'File selected — ready to analyse';
    document.getElementById('submitCV').disabled = false;
    document.getElementById('analyseOptions').style.display = 'block';
  }

  function showReview(cv_data) {
    document.getElementById('uploadZone').style.display = 'none';
    document.getElementById('analyseOptions').style.display = 'none';
    document.getElementById('reviewSection').style.display = 'block';

    function formatField(val) {
      if (!val || (Array.isArray(val) && val.length === 0)) return 'None found';
      if (Array.isArray(val)) {
        return val.map(item => {
          if (typeof item === 'object') return Object.values(item).filter(Boolean).join(' | ');
          return item;
        }).join('<br>');
      }
      return val;
    }

    document.getElementById('reviewContent').innerHTML = `
      <p><strong>Name:</strong> ${cv_data.name || 'Not found'}</p>
      <p><strong>Email:</strong> ${cv_data.email || 'Not found'}</p>
      <p><strong>Education:</strong><br>${formatField(cv_data.education)}</p>
      <p><strong>Skills:</strong><br>${formatField(cv_data.skills)}</p>
      <p><strong>Experience:</strong><br>${formatField(cv_data.experience)}</p>
      <p><strong>Certifications:</strong><br>${formatField(cv_data.certifications)}</p>
      <p><strong>Awards:</strong><br>${formatField(cv_data.awards)}</p>
    `;
  }

  // --- Analyse My CV button (rule-based) ---
  const submitCV = document.getElementById('submitCV');
  if (submitCV) {
    submitCV.addEventListener('click', function() {
      if (!selectedFile) return;

      const formData = new FormData();
      formData.append('cv', selectedFile);
      formData.append('use_ai', 'false');

      submitCV.textContent = 'Uploading...';
      submitCV.disabled = true;

      fetch('/parse-cv', {
        method: 'POST',
        body: formData
      })
      .then(res => res.json())
      .then(data => {
        if (data.success) {
          showReview(data.cv_data);
        } else {
          alert('Something went wrong. Please try again.');
          submitCV.textContent = 'Analyse My CV';
          submitCV.disabled = false;
        }
      })
      .catch(err => {
        alert('Upload failed. Please try again.');
        submitCV.textContent = 'Analyse My CV';
        submitCV.disabled = false;
      });
    });
  }

  // --- Looks good — Continue button ---
  const confirmCV = document.getElementById('confirmCV');
  if (confirmCV) {
    confirmCV.addEventListener('click', function() {
      window.location.href = '/questions';
    });
  }

}

// ============================================
// QUESTIONS PAGE
// ============================================

const questionsForm = document.getElementById('questionsForm');

if (questionsForm) {
  questionsForm.addEventListener('submit', function(e) {
    e.preventDefault();

    const formData = new FormData(this);

    const tasks = Array.from(document.querySelectorAll('input[name="tasks"]:checked')).map(el => el.value);
    const values = Array.from(document.querySelectorAll('input[name="values"]:checked')).map(el => el.value);

    const answers = {
      industry: formData.get('industry'),
      environment: formData.get('environment'),
      tasks: tasks,
      qualification: formData.get('qualification'),
      has_experience: formData.get('has_experience'),
      goal_3yr: formData.get('goal_3yr'),
      goal_10yr: formData.get('goal_10yr'),
      values: values,
      open_to_other: formData.get('open_to_other'),
      target_roles: formData.get('target_roles')
    };

    const submitBtn = document.getElementById('submitQuestions');
    submitBtn.textContent = 'Processing...';
    submitBtn.disabled = true;

    fetch('/submit-questions', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(answers)
    })
    .then(res => res.json())
    .then(data => {
      if (data.success) {
        window.location.href = '/results';
      } else {
        alert('Something went wrong. Please try again.');
        submitBtn.textContent = 'Generate My Recommendations';
        submitBtn.disabled = false;
      }
    })
    .catch(err => {
      alert('Submission failed. Please try again.');
      submitBtn.textContent = 'Generate My Recommendations';
      submitBtn.disabled = false;
    });
  });
}

// ============================================
// RESULTS PAGE
// ============================================

if (typeof recommendations !== 'undefined') {

  let activeIndex = 0;

  function renderRoadmap(index) {
    const roadmap = recommendations[index].roadmap;
    let html = '';
    roadmap.forEach(function(step, i) {
      html += `
        <div class="rm-step">
          <div class="rm-left">
            <div class="rm-dot ${i === 0 ? 'now' : ''}">${i === 0 ? 'Now' : 'Y' + (i + 1)}</div>
            ${i < roadmap.length - 1 ? '<div class="rm-line"></div>' : ''}
          </div>
          <div class="rm-content">
            <div class="rm-label">${step.label}</div>
            <div class="rm-title">${step.title}</div>
            <div class="rm-desc">${step.desc}</div>
          </div>
        </div>
      `;
    });
    document.getElementById('roadmapContent').innerHTML = html;
  }

  function renderSkillsGap(index) {
    const gaps = recommendations[index].skills_gap;
    let html = '';
    gaps.forEach(function(gap) {
      html += `
        <div class="gap-row">
          <div class="gap-name">${gap.name}</div>
          <div class="gap-level">${gap.level}</div>
          <div class="gap-bar-wrap">
            <div class="gap-bar" style="width:${gap.pct}%;"></div>
          </div>
          <div class="gap-action">${gap.action}</div>
        </div>
      `;
    });
    document.getElementById('skillsGapContent').innerHTML = html;
  }

  function renderRoleFacts(index) {
    const rec = recommendations[index];
    document.getElementById('roleFactsContent').innerHTML = `
      <div class="fact-card">
        <div class="fact-val">${rec.salary}</div>
        <div class="fact-lbl">Typical salary / month</div>
      </div>
      <div class="fact-card">
        <div class="fact-val">${rec.time_to_qualify}</div>
        <div class="fact-lbl">Average time to qualify</div>
      </div>
      <div class="fact-card">
        <div class="fact-val">${rec.demand}</div>
        <div class="fact-lbl">Market demand</div>
      </div>
      <div class="fact-card">
        <div class="fact-val">${rec.outlook}</div>
        <div class="fact-lbl">Industry outlook</div>
      </div>
    `;
  }

  function renderSwitcher(index) {
    let html = '';
    recommendations.forEach(function(rec, i) {
      if (i !== index) {
        html += `
          <div class="switcher-card" onclick="selectPath(${i})">
            <div class="badge ${i === 0 ? 'badge-best' : i === 1 ? 'badge-stretch' : 'badge-alt'}">${rec.label}</div>
            <div class="path-role">${rec.title}</div>
            <div class="path-dept">${rec.department}</div>
            <div class="bar-meta">${rec.match_pct}% match · ${rec.time_to_qualify}</div>
          </div>
        `;
      }
    });
    document.getElementById('switcherContent').innerHTML = html;
  }

  function selectPath(i) {
    activeIndex = i;
    for (let j = 0; j < 3; j++) {
      const card = document.getElementById('pc' + j);
      if (card) card.classList.toggle('active', j === i);
    }
    renderRoadmap(i);
    renderSkillsGap(i);
    renderRoleFacts(i);
    renderSwitcher(i);
    document.getElementById('pathSwitcher').style.display = 'none';
  }

  function switchTab(i) {
    for (let j = 0; j < 3; j++) {
      const tab = document.getElementById('dt' + j);
      const panel = document.getElementById('dp' + j);
      if (tab) tab.classList.toggle('active', j === i);
      if (panel) panel.classList.toggle('active', j === i);
    }
  }

  const explorePaths = document.getElementById('explorePaths');
  if (explorePaths) {
    explorePaths.addEventListener('click', function() {
      const switcher = document.getElementById('pathSwitcher');
      switcher.style.display = switcher.style.display === 'none' ? 'block' : 'none';
      renderSwitcher(activeIndex);
    });
  }

  renderRoadmap(0);
  renderSkillsGap(0);
  renderRoleFacts(0);

  // --- Talent pool form ---
  const submitTalent = document.getElementById('submitTalent');
  if (submitTalent) {
    submitTalent.addEventListener('click', function() {
      const name = document.getElementById('talentName').value.trim();
      const email = document.getElementById('talentEmail').value.trim();
      const phone = document.getElementById('talentPhone').value.trim();

      if (!name || !email) {
        alert('Please enter your name and email.');
        return;
      }

      const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
      if (!emailRegex.test(email)) {
        alert('Please enter a valid email address.');
        return;
      }

      submitTalent.textContent = 'Submitting...';
      submitTalent.disabled = true;

      fetch('/submit-talent', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name,
          email,
          phone,
          recommended_role: recommendations[0].title,
          match_pct: recommendations[0].match_pct
        })
      })
      .then(res => res.json())
      .then(data => {
        if (data.success) {
          document.getElementById('talentForm').style.display = 'none';
          document.getElementById('talentSuccess').style.display = 'block';
        } else {
          alert('Something went wrong. Please try again.');
          submitTalent.textContent = 'Add Me to the Talent Pool';
          submitTalent.disabled = false;
        }
      })
      .catch(err => {
        alert('Submission failed. Please try again.');
        submitTalent.textContent = 'Add Me to the Talent Pool';
        submitTalent.disabled = false;
      });
    });
  }

}