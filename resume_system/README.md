# RecruitPro - AI Resume Screening System
## Setup & Deployment Guide

### Requirements
- Python 3.9+
- MySQL (or SQLite for testing)

### Installation

1. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

2. **Configure database** (open `app/__init__.py`):
   - For **SQLite** (testing): already configured, no changes needed
   - For **MySQL** (production):
     ```python
     app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://USERNAME:PASSWORD@localhost/resume_db'
     ```
     Then create the database in MySQL:
     ```sql
     CREATE DATABASE resume_db;
     ```

3. **Run the application:**
```bash
python run.py
```

4. **Open browser:** http://localhost:5000

---

### Default Admin Account
- **Email:** admin@system.com
- **Password:** admin123

---

### User Roles
| Role | What they can do |
|---|---|
| Candidate | Register, upload resume, apply for jobs, view status |
| Recruiter | Post jobs, view/rank candidates, schedule interviews |
| Admin | Manage all users, view reports |

---

### How Resume Screening Works
1. Candidate uploads resume (PDF, DOCX, or TXT)
2. System extracts text from the file
3. Extracted text is compared against job's required skills (keyword matching)
4. Match score (0–100%) is calculated and candidates are ranked

---

### Project Structure
```
resume_system/
├── run.py                  # Entry point
├── requirements.txt
└── app/
    ├── __init__.py         # App factory, DB init
    ├── models.py           # Database models
    ├── utils.py            # Resume parsing & scoring
    ├── routes/
    │   ├── auth.py         # Login, register, logout
    │   ├── candidate.py    # Candidate features
    │   ├── recruiter.py    # Recruiter features
    │   └── admin.py        # Admin features
    └── templates/          # HTML pages
```
