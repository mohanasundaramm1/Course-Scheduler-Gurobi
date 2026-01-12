# CSUEB Course Scheduler - Complete System Documentation

## Table of Contents
1. [System Overview](#system-overview)
2. [Architecture](#architecture)
3. [Database Schema](#database-schema)
4. [Optimization Engine](#optimization-engine)
5. [API Endpoints](#api-endpoints)
6. [Frontend Components](#frontend-components)
7. [Setup & Deployment](#setup--deployment)
8. [Usage Guide](#usage-guide)

---

## System Overview

The CSUEB Course Scheduler is an intelligent academic advising tool that uses **Mixed-Integer Programming (MIP)** with **Gurobi** to generate optimal course schedules for students in the Master of Science in Business Analytics (MSBA) program.

### Key Features
- **Automated Schedule Generation**: Creates multi-term schedules respecting prerequisites and credit limits
- **Three Optimization Modes**: Standard, Balanced Load, and Fast Track
- **Transfer Credit Support**: Recognizes external credits and maps them to internal requirements
- **Database-Driven Logic**: Course classifications (Foundation/Core/Elective) stored in database
- **Authentication**: JWT-based authentication for advisors and students
- **Modern UI**: CSUEB-branded interface with interactive configuration

---

## Architecture

### Technology Stack

**Backend:**
- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - ORM for database operations
- **Gurobi** - Mathematical optimization solver
- **PostgreSQL** - Relational database
- **JWT** - Authentication tokens
- **Uvicorn** - ASGI server

**Frontend:**
- **React** - UI framework
- **TypeScript** - Type-safe JavaScript
- **Vite** - Build tool
- **Tailwind CSS v3** - Styling framework
- **Axios** - HTTP client
- **Material-UI** - Component library

### System Architecture Diagram

```
┌─────────────────┐
│   Frontend      │
│   (React)       │
│   Port: 5173    │
└────────┬────────┘
         │ HTTP/JSON
         ▼
┌─────────────────┐
│   FastAPI       │
│   Backend       │
│   Port: 8000    │
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌─────────┐ ┌──────────┐
│PostgreSQL│ │  Gurobi  │
│ Database │ │ Optimizer│
└──────────┘ └──────────┘
```

---

## Database Schema

### Core Tables

#### 1. **programs**
Defines academic programs (MSBA, BSBA, etc.)
```sql
- id (PK): Program identifier (e.g., "MSBA")
- name: Full program name
- level: "UG" or "GR" (Undergraduate/Graduate)
- total_credits: Required credits to graduate (e.g., 30 for MSBA)
- concentration_required: Boolean
```

#### 2. **courses**
All available courses in the catalog
```sql
- id (PK): Course code (e.g., "BAN601")
- code: Same as id
- title: Course name
- credits: Credit hours (typically 3)
- level: "UG" or "GR"
- department: Department code (e.g., "BAN", "MGMT")
```

#### 3. **program_courses** ⭐ CRITICAL
Maps courses to programs and defines their type
```sql
- program_id (PK): Foreign key to programs
- course_id (PK): Foreign key to courses
- concentration_id (PK): Empty string or concentration name
- type: "foundation" | "core" | "elective" | "concentration"
- is_required: Boolean (true for mandatory courses)
```

**This table is the "brain" of the optimizer** - it tells the system:
- Which courses are Foundation (must be taken first)
- Which courses are Core (required after foundation)
- Which courses are Electives (optional fillers)

#### 4. **prerequisites**
Defines course dependencies
```sql
- course_id (PK): Course that has a prerequisite
- prereq_id (PK): Course that must be completed first
```

#### 5. **students**
Student records
```sql
- id (PK): Student ID
- name: Full name
- program_id: Foreign key to programs
- start_term: When they started (e.g., "Spring2026")
- expected_graduation: Target graduation term
```

#### 6. **student_enrollments**
Course completion history
```sql
- student_id (PK): Foreign key to students
- course_id (PK): Foreign key to courses
- term (PK): When taken
- status: "completed" | "in_progress" | "planned"
- grade: Letter grade
```

#### 7. **student_transfers**
External transfer credits
```sql
- id (PK): Auto-increment
- student_id: Foreign key to students
- course_id: Internal course this satisfies (nullable)
- source_institution: Where credit came from
- credits: Number of credits
- applied_to: Category (e.g., "Foundation", "Elective")
```

---

## Optimization Engine

### How It Works

The optimization engine (`backend/app/logic.py`) uses **Gurobi** to solve a Mixed-Integer Programming problem.

### Decision Variables

```python
x[course_id, term] ∈ {0, 1}
```
- `x[c, t] = 1` means "Take course c in term t"
- `x[c, t] = 0` means "Do not take course c in term t"

### Constraints

#### A. Mandatory Courses
For courses where `is_required = True`:
```python
∑(x[c, t] for t in TERMS) = 1
```
Must be taken exactly once.

#### B. Uniqueness
For electives:
```python
∑(x[c, t] for t in TERMS) ≤ 1
```
Can be taken at most once.

#### C. Credit Limits
Per-term credit caps:
```python
∑(x[c, t] × credits[c]) ≤ max_credits  # Standard terms (15)
∑(x[c, t] × credits[c]) ≤ 6            # Summer terms
```

#### D. Total Program Credits
Must earn enough to graduate:
```python
∑(x[c, t] × credits[c]) + earned_credits ≥ total_required
```

#### E. Prerequisites
Course c cannot be taken in term t unless prerequisite p was completed in an earlier term:
```python
x[c, t] ≤ ∑(x[p, t_prev] for t_prev < t) + completed[p]
```

### Objective Functions

#### 1. Standard Mode (Default)
Maximize priority-weighted completion with moderate time discount:
```python
Maximize: ∑(weight[c] × discount[t] × x[c, t])

where:
  weight[c] = 5000 if foundation
            = 1000 if core
            = 500  if concentration
            = 10   if elective
  
  discount[t] = 1.0 - (0.05 × term_index)
```

**Effect**: Foundation courses scheduled first, then core, then electives.

#### 2. Balanced Mode
Minimize variance in term loads while respecting priority:
```python
Maximize: ∑(weight[c] × discount[t] × x[c, t]) 
          - 5 × ∑(deviation[t])

where deviation[t] = |load[t] - average_load|
```

**Effect**: Distributes courses evenly across terms while maintaining Foundation → Core → Elective order.

#### 3. Fast Track Mode
Aggressive early completion:
```python
Maximize: ∑(weight[c] × discount[t] × x[c, t])

where discount[t] = 1.0 - (0.2 × term_index)  # 4x stronger
```

**Effect**: Packs as many courses as possible into early terms.

### Course Sequencing Logic

The optimizer enforces this strict hierarchy:

```
1. FOUNDATION (BAN601, BAN602)
   ↓
2. CORE (BAN610, BAN620, BAN630, BAN632, MGMT601, MKTG612)
   ↓
3. ELECTIVES (BAN670, BAN671, BAN672, etc.)
   ↓
4. CAPSTONE (BAN693)
```

This is achieved through:
1. **High weights** for foundation (5000) vs electives (10)
2. **Prerequisites** in the database
3. **Time discount** that favors earlier terms

---

## API Endpoints

### Authentication

#### POST `/auth/login`
Login to get JWT token
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@csueb.edu&password=admin123"

Response:
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

### Student Data

#### GET `/students`
List all students (requires authentication)
```bash
curl http://localhost:8000/students \
  -H "Authorization: Bearer <token>"
```

#### GET `/students/{student_id}`
Get specific student details
```bash
curl http://localhost:8000/students/st001 \
  -H "Authorization: Bearer <token>"
```

#### GET `/students/{student_id}/progress`
Get student's degree progress
```bash
curl http://localhost:8000/students/st001/progress \
  -H "Authorization: Bearer <token>"

Response:
{
  "student_id": "st001",
  "program": "Master of Science in Business Analytics",
  "total_required": 30,
  "total_earned": 6,
  "transfer_credits": 0,
  "enrolled_credits": 6,
  "progress_percentage": 20,
  "remaining_credits": 24
}
```

### Optimization

#### POST `/optimize/{student_id}`
Generate optimal schedule
```bash
curl -X POST http://localhost:8000/optimize/st001 \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "max_credits": 15,
    "target_term": "Spring2026",
    "include_summer": true,
    "mode": "standard"
  }'

Response:
{
  "student_id": "st001",
  "total_credits": 30,
  "status": "OPTIMAL_PLAN",
  "recommended_courses": [
    {"course_id": "BAN601", "term": "Spring2026", "section": 1},
    {"course_id": "BAN602", "term": "Spring2026", "section": 1},
    ...
  ]
}
```

**Parameters:**
- `max_credits`: Maximum credits per term (default: 15)
- `target_term`: Starting term (e.g., "Spring2026")
- `include_summer`: Include summer terms (default: true)
- `mode`: "standard" | "balanced" | "fast" (default: "standard")

---

## Frontend Components

### 1. **App.tsx**
Main application component
- Manages authentication state
- Fetches student data
- Handles optimization workflow
- Renders dashboard with student cards

### 2. **Navbar.tsx**
CSUEB-branded navigation bar
- Black background (#000000)
- White "CAL STATE EAST BAY" logo
- User info and sign out button

### 3. **LoginPage.tsx**
Authentication interface
- Email/password form
- JWT token storage
- Redirect on success

### 4. **RoadToGraduation.tsx**
Progress visualization component
- Shows credits earned vs required
- Progress bar with percentage
- Color-coded status

### 5. **ScheduleTimeline.tsx**
Results display modal
- Shows recommended courses by term
- Interactive timeline view
- Export/print functionality

### Configuration Modal
Interactive wizard for optimization parameters:
- **Start Term**: Dropdown (Spring/Summer/Fall 2026)
- **Max Credits**: Slider (3-21 credits)
- **Optimization Mode**: Dropdown with descriptions
  - Standard: "Prioritizes core courses with moderate pacing"
  - Balanced: "Distributes credits evenly across terms"
  - Fast Track: "Maximizes courses in early terms for quick graduation"
- **Include Summer**: Checkbox

---

## Setup & Deployment

### Prerequisites
- Python 3.9+
- Node.js 16+
- PostgreSQL 13+
- Gurobi license (academic or commercial)

### Backend Setup

```bash
# 1. Navigate to backend
cd backend

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set environment variables
export DATABASE_URL="postgresql://user:password@localhost:5432/csueb_advisor"
export GUROBI_HOME="/path/to/gurobi"

# 5. Seed database
python seed_detailed_data.py

# 6. Run server
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
# 1. Navigate to frontend
cd frontend

# 2. Install dependencies
npm install

# 3. Set environment variables (optional)
echo "VITE_API_URL=http://localhost:8000" > .env

# 4. Run development server
npm run dev

# 5. Build for production
npm run build
```

### Database Seeding

The `seed_detailed_data.py` script creates:
- **2 Programs**: BSBA (UG), MSBA (GR)
- **16 Courses**: 2 foundation, 6 core, 1 capstone, 7 electives
- **ProgramCourse mappings**: Defines course types
- **Prerequisites**: Enforces course dependencies
- **2 Students**: Alice (new), Bob (continuing)
- **Sample enrollments**: Bob has completed foundation

---

## Usage Guide

### For Advisors

#### 1. Login
Navigate to `http://localhost:5173` and login with:
- Email: `admin@csueb.edu`
- Password: `admin123`

#### 2. View Student Roster
The dashboard shows all active students with:
- Name and ID
- Program
- Progress bar (credits earned/required)
- Recent completed courses

#### 3. Generate Schedule
Click "Generate Schedule" on any student card:

**Step 1: Configure Parameters**
- Select start term
- Adjust max credits per term
- Choose optimization mode
- Toggle summer inclusion

**Step 2: Run Optimization**
Click "Run Optimizer" - the system will:
1. Fetch student's history
2. Identify completed courses
3. Apply transfer credits
4. Build Gurobi model
5. Solve optimization problem
6. Return recommended schedule

**Step 3: Review Results**
The timeline shows:
- Courses grouped by term
- Color-coded by type (Foundation/Core/Elective)
- Total credits per term
- Prerequisite flow

#### 4. Interpret Modes

**Use Standard Mode when:**
- Student wants typical graduation pace
- No special constraints

**Use Balanced Mode when:**
- Student needs consistent workload
- Avoiding burnout is priority
- Working part-time

**Use Fast Track when:**
- Student wants to graduate ASAP
- Can handle heavy course loads
- Has strong academic background

### For Developers

#### Adding a New Course

1. **Add to database:**
```python
db.add(models.Course(
    id="BAN999",
    code="BAN999",
    title="New Analytics Course",
    level="GR",
    department="BAN",
    credits=3
))
```

2. **Add to program:**
```python
db.add(models.ProgramCourse(
    program_id="MSBA",
    course_id="BAN999",
    type="elective",  # or "core", "foundation"
    is_required=False,
    concentration_id=""
))
```

3. **Add prerequisites (if any):**
```python
db.add(models.Prerequisite(
    course_id="BAN999",
    prereq_id="BAN620"  # Requires Data Mining
))
```

#### Modifying Optimization Logic

Edit `backend/app/logic.py`:

```python
# Change weights
if course_type == "foundation":
    base_weight = 10000  # Increase priority

# Change time discount
discount = 1.0 - (0.1 * t_idx)  # More aggressive

# Add custom constraints
m.addConstr(
    x["BAN601", "Spring2026"] == 1,
    "Force_BAN601_Spring"
)
```

---

## Troubleshooting

### Common Issues

#### 1. "INFEASIBLE" Status
**Cause**: No valid schedule exists
**Solutions:**
- Increase max_credits
- Extend time horizon (more terms)
- Check if prerequisites are blocking courses
- Verify student hasn't already completed required courses

#### 2. Courses Scheduled Out of Order
**Cause**: Missing ProgramCourse entries
**Solution:**
```bash
cd backend
python seed_detailed_data.py  # Re-seed database
```

#### 3. Frontend Can't Connect to Backend
**Cause**: CORS or network issue
**Solution:**
- Check backend is running: `curl http://localhost:8000/health`
- Verify CORS origins in `backend/app/main.py`
- Check `VITE_API_URL` in frontend `.env`

#### 4. Gurobi License Error
**Cause**: Invalid or expired license
**Solution:**
- Verify license: `gurobi_cl --license`
- Set `GUROBI_HOME` environment variable
- For academic use, get free license from gurobi.com

---

## Performance Considerations

### Optimization Speed
- **Small problems** (1 student, 3 terms): < 1 second
- **Medium problems** (1 student, 6 terms): 1-3 seconds
- **Large problems** (1 student, 10 terms): 3-10 seconds

### Scaling
The system can handle:
- **Students**: Unlimited (database-limited)
- **Courses**: 100+ per program
- **Terms**: 10+ term horizon
- **Concurrent requests**: 50+ (with proper server)

### Optimization Tips
1. **Limit term horizon**: Use 4-6 terms instead of 10+
2. **Filter courses**: Only include relevant level (UG/GR)
3. **Use Gurobi parameters**:
   ```python
   m.setParam('TimeLimit', 30)  # 30 second timeout
   m.setParam('MIPGap', 0.01)   # 1% optimality gap
   ```

---

## Security

### Authentication
- JWT tokens with 30-minute expiration
- Passwords hashed with bcrypt
- HTTPS recommended for production

### Best Practices
1. **Change default credentials** in production
2. **Use environment variables** for secrets
3. **Enable HTTPS** with SSL certificates
4. **Implement rate limiting** on API endpoints
5. **Validate all inputs** on backend

---

## Future Enhancements

### Planned Features
1. **Conflict Detection UI**: Show why courses can't be scheduled
2. **Multi-student Optimization**: Batch schedule generation
3. **What-if Analysis**: Compare different scenarios
4. **Course Demand Forecasting**: Predict enrollment
5. **Mobile App**: React Native version
6. **Email Notifications**: Send schedules to students
7. **Calendar Export**: iCal/Google Calendar integration

### Potential Improvements
1. **Machine Learning**: Predict student success in courses
2. **Real-time Collaboration**: Multiple advisors editing
3. **Advanced Prerequisites**: OR logic, corequisites
4. **Room Scheduling**: Integrate classroom availability
5. **Faculty Preferences**: Consider instructor availability

---

## License & Credits

**Developed for**: California State University, East Bay
**Technology**: Gurobi Optimization, FastAPI, React
**License**: Academic/Internal Use

For questions or support, contact the CSUEB IT department.

---

**Last Updated**: January 2026
**Version**: 1.0.0
