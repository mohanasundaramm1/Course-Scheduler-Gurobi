# CSUEB Course Recommender System
## Project Requirements Document (PRD)

**Project Status:** Planning Phase  
**Document Version:** 1.0  
**Last Updated:** January 6, 2026  
**Single Source of Truth:** This document

---

## Table of Contents
1. [Executive Summary](#executive-summary)
2. [Project Scope](#project-scope)
3. [System Architecture](#system-architecture)
4. [Database Schema](#database-schema)
5. [Feature Requirements](#feature-requirements)
6. [Non-Functional Requirements](#non-functional-requirements)
7. [Development Roadmap](#development-roadmap)
8. [Day-by-Day Task Breakdown](#day-by-day-task-breakdown)
9. [Production Deployment Checklist](#production-deployment-checklist)
10. [Success Metrics](#success-metrics)

---

## Executive Summary

The **CSUEB Course Recommender System** is an intelligent academic advising platform designed to help students navigate degree requirements, manage course prerequisites, and optimize their course schedules. The system serves three distinct user groups:
- **Undergraduate Students** (BSBA, BABA)
- **Graduate Students** (MSBA)
- **Academic Advisors** (Course planning & schedule optimization)

**Key Business Objectives:**
- Reduce student-advisor interaction time by 40%
- Improve degree completion rate through intelligent prerequisites tracking
- Enable data-driven course scheduling and capacity planning
- Provide real-time analytics on student progress and program health
- Scale to support 5,000+ active students and 2,500+ annual enrollments

**Target Launch:** May 2026 (Before Fall 2026 semester)  
**Current Phase:** Requirements & Schema Design  
**Technology Stack:** PostgreSQL, Python/FastAPI, React.js, Docker, AWS

---

## Project Scope

### In-Scope Features
1. **Course Catalog Management**
   - Central repository of all courses across all programs
   - Course metadata (code, title, credits, prerequisites, department)
   - Version control (catalog_year tracking)

2. **Program & Concentration Management**
   - BSBA, BABA (undergraduate), MSBA (graduate)
   - Dynamic concentration assignments (Finance, Information Systems & Supply Chain Analytics)
   - Program requirement mapping (core vs elective courses)

3. **Student Academic Records**
   - Complete enrollment history (completed, in-progress, planned)
   - Grade tracking and GPA calculations
   - Transfer credit mapping and equivalency management
   - Prerequisite satisfaction verification

4. **Schedule Optimization Engine**
   - Multi-mode scheduling (core_first, balanced, light_load)
   - Conflict detection (time, capacity, prerequisites)
   - Recommendation generation based on student goals
   - What-if scenario planning

5. **Analytics & Reporting Dashboard**
   - Student progress tracking (credits earned, remaining courses)
   - Program health metrics (course capacity utilization, enrollment trends)
   - Advisor workload analytics
   - Early intervention alerts (students at risk of falling behind)

6. **Advisor Portal**
   - Student lookup and profile management
   - Manual course assignment capabilities
   - Notes and intervention tracking
   - Batch operations for term planning

### Out-of-Scope (Phase 2+)
- Email notifications & integration with Banner SIS
- Mobile app (iOS/Android)
- AI-powered personalized recommendations using ML models
- Integration with campus payment/registration systems
- Learning outcome tracking and competency mapping

---

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    CLIENT LAYER                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Student UI   │  │ Advisor UI   │  │ Admin Panel  │      │
│  │  (React)     │  │  (React)     │  │  (React)    │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────┴──────────────────────────────────┐
│                    API LAYER (FastAPI)                      │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Authentication | Course | Student | Scheduler Routes│  │
│  │ Rate Limiting | Request Validation | Error Handling │  │
│  └──────────────────────────────────────────────────────┘  │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────┴──────────────────────────────────┐
│               BUSINESS LOGIC LAYER (Python)                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │ Scheduler    │  │ Validator    │  │ Recommender  │    │
│  │ Engine       │  │ (Prereqs)    │  │ Engine       │    │
│  └──────────────┘  └──────────────┘  └──────────────┘    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │ Analytics    │  │ Cache Layer  │  │ Queue Manager│    │
│  │ Service      │  │ (Redis)      │  │ (Celery)     │    │
│  └──────────────┘  └──────────────┘  └──────────────┘    │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────┴──────────────────────────────────┐
│                  DATA ACCESS LAYER (ORM)                    │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ SQLAlchemy ORM | Connection Pooling | Query Caching │  │
│  └──────────────────────────────────────────────────────┘  │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────┴──────────────────────────────────┐
│                   DATABASE LAYER                            │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ PostgreSQL 14+ (Replication + Failover)             │  │
│  │ Primary DB | Read Replicas | Backup Instance        │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Infrastructure & DevOps

```
┌─────────────────────────────────────────────────────────┐
│                    AWS Infrastructure                   │
├─────────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────────────────┐ │
│  │ Load Balancer (ALB)                                │ │
│  │ - TLS/SSL termination                              │ │
│  │ - Auto-scaling rules                               │ │
│  └────────────────────────────────────────────────────┘ │
│           ↓                                              │
│  ┌────────────────────────────────────────────────────┐ │
│  │ ECS Cluster (Fargate - Containerized)             │ │
│  │ - API Container (3+ replicas)                      │ │
│  │ - Worker Container (Celery)                        │ │
│  │ - Nginx Container (for static assets)              │ │
│  └────────────────────────────────────────────────────┘ │
│           ↓                                              │
│  ┌────────────────────────────────────────────────────┐ │
│  │ Database (RDS - PostgreSQL 14+)                    │ │
│  │ - Multi-AZ deployment                              │ │
│  │ - Automated backups (30-day retention)             │ │
│  │ - Read replicas for analytics queries              │ │
│  └────────────────────────────────────────────────────┘ │
│           ↓                                              │
│  ┌────────────────────────────────────────────────────┐ │
│  │ Cache & Queue Services                             │ │
│  │ - ElastiCache (Redis) for session & query cache   │ │
│  │ - SQS or RabbitMQ for async job queue             │ │
│  └────────────────────────────────────────────────────┘ │
│           ↓                                              │
│  ┌────────────────────────────────────────────────────┐ │
│  │ Storage & Monitoring                               │ │
│  │ - S3 for logs, exports, backups                    │ │
│  │ - CloudWatch for metrics, alarms, dashboards      │ │
│  │ - X-Ray for distributed tracing                    │ │
│  └────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

---

## Database Schema

### Core Tables

**programs**
- Primary key: `id` (VARCHAR 20)
- Fields: name, level (UG/GR), total_credits, concentration_required, description, catalog_year
- Constraints: Unique name, CHECK on level
- Indexes: (id), implicit PK index
- Records: 3 (BSBA, BABA, MSBA)

**courses**
- Primary key: `id` (VARCHAR 20)
- Fields: code, title, credits, level, department, description, units_earned
- Constraints: Unique code, CHECK on credits > 0 and level values
- Indexes: (department), (level)
- Records: 50+ courses across 8+ departments
- Partitioning Strategy (Production): By level (UG/GR) for query optimization

**course_offerings**
- Primary key: `id` (SERIAL)
- Foreign keys: course_id (courses), term (VARCHAR 20)
- Fields: sections_count, capacity
- Constraints: UNIQUE(course_id, term)
- Indexes: (term), (course_id)
- Records: All courses × 2 terms minimum

**time_slots**
- Primary key: `id` (VARCHAR 50)
- Foreign key: course_id (courses)
- Fields: section, day_pattern, start_time, end_time, room_code, instructor_name, capacity
- Constraints: CHECK day_pattern IN ('MWF', 'TTh', 'MW', 'TR', 'Online')
- Indexes: (course_id), (day_pattern)
- Records: Typically 2 sections per UG course, 1+ per GR course

**prerequisites**
- Composite primary key: (course_id, prereq_id)
- Fields: Links courses to their prerequisites
- Constraints: CHECK course_id != prereq_id
- Indexes: (prereq_id) for reverse lookups
- Records: 17+ prerequisite relationships

**program_courses**
- Composite primary key: (program_id, course_id, type, concentration_id)
- Foreign keys: program_id, course_id
- Fields: type (core/elective), concentration_id, min_in_concentration, is_required
- Constraints: CHECK type IN ('core', 'elective')
- Indexes: (program_id), (concentration_id)
- Strategy: Supports flexible elective groups (e.g., "pick 4 from Finance electives")

**students**
- Primary key: `id` (VARCHAR 50)
- Foreign key: program_id (programs)
- Fields: name, concentration_id, start_term, expected_graduation, email, phone
- Indexes: (program_id), (concentration_id)
- Records: 5,000+ at production scale
- Soft-delete column (optional): `is_active` BOOLEAN DEFAULT TRUE

**student_enrollments**
- Composite primary key: (student_id, course_id, term)
- Foreign keys: student_id (students), course_id (courses)
- Fields: status (completed/in_progress/planned), grade, term
- Constraints: CHECK status values
- Indexes: (student_id), (status), (term)
- Records: 2,500+ annual enrollments
- Partitioning Strategy (Production): By term for performance

**student_transfers**
- Primary key: `id` (SERIAL)
- Foreign keys: student_id (students), course_id (courses, nullable)
- Fields: source_institution, credits, applied_to, description, approved_by_advisor
- Indexes: (student_id)
- Records: ~500-1000 annually

**student_goals**
- Primary key: `id` (SERIAL)
- Foreign key: student_id (students)
- Fields: target_term, goal_mode, max_credits, prefer_online, notes, created_by
- Constraints: UNIQUE(student_id, target_term, goal_mode), CHECK max_credits 9-18
- Indexes: (student_id)
- Purpose: Stores advisor optimization preferences

### Views (Query Optimization)

**v_course_prerequisites**
- Lists all course → prerequisite relationships with course details
- Used by: Prerequisite checker, student transcript review

**v_program_requirements**
- Aggregates course counts and credit totals per program/concentration/type
- Used by: Progress tracking, degree audit reports

**v_student_progress**
- Single-query summary of each student's completion status
- Used by: Dashboard, early intervention alerts, advising meetings

### Production Database Considerations

1. **Replication**: Multi-AZ RDS with read replicas
2. **Backup Strategy**: 
   - Daily automated snapshots (30-day retention)
   - Weekly encrypted exports to S3
   - Point-in-time recovery enabled
3. **Connection Pooling**: PgBouncer or RDS Proxy (max 50 concurrent connections)
4. **Query Optimization**:
   - Materialized views for analytics queries
   - Query result caching (Redis, 1-hour TTL)
   - Slow query logging (> 1 second queries logged)
5. **Security**:
   - Encrypted at rest (AWS KMS)
   - Encrypted in transit (SSL/TLS)
   - Row-level security (RLS) for student data isolation
   - IAM role-based access control

---

## Feature Requirements

### Feature 1: Student Dashboard
**Priority:** P0 (Critical)  
**Complexity:** Medium  
**Estimated Effort:** 40 hours

**Functional Requirements:**
- Display student profile (name, program, concentration, start date, expected graduation)
- Show completed courses with grades and cumulative GPA
- Display in-progress courses with status
- Show remaining required courses (core + concentration-specific)
- Show elective requirements with progress (e.g., "3 of 4 completed")
- Calendar view of upcoming course schedules (next 2 terms)
- Progress bar showing credits earned vs. required
- List transfer credits applied
- Course planner: drag-and-drop term assignment (what-if scenario)

**Technical Requirements:**
- RESTful API endpoint: `/api/v1/students/{student_id}/dashboard`
- Response time: < 500ms
- Cache layer: 5-minute TTL for static data
- Pagination: Support up to 50 courses per view

**UI Mockup Elements:**
- Header: Student name, program, expected graduation date
- Left sidebar: Navigation (Dashboard, Planner, Transcript, Settings)
- Main content: Progress cards, course tables, calendar widget
- Responsive: Desktop first, mobile support required

---

### Feature 2: Prerequisite Validation Engine
**Priority:** P0 (Critical)  
**Complexity:** High  
**Estimated Effort:** 60 hours

**Functional Requirements:**
- Check if student has completed all prerequisites for a given course
- Provide detailed prerequisite report (which are satisfied, which are missing)
- Support prerequisite chains (e.g., ACCT210 → ACCT215 → ACCT320)
- Handle co-requisite courses (take simultaneously)
- Flag courses student is not ready for
- Recommend next courses based on completed prerequisites
- Generate prerequisite dependency graph visualization

**Technical Requirements:**
- Algorithm: Directed Acyclic Graph (DAG) traversal
- Caching: Prerequisite paths cached in Redis
- Performance: Validate prerequisites for 20 courses in < 100ms
- API endpoint: `/api/v1/courses/{course_id}/prerequisites/check`

**Edge Cases to Handle:**
- Student with transfer credits (partial prerequisites from other institution)
- Waived prerequisites (advisor override)
- Courses with multiple prerequisite paths (OR logic)
- Updating prerequisites mid-semester

---

### Feature 3: Schedule Optimizer
**Priority:** P0 (Critical)  
**Complexity:** Very High  
**Estimated Effort:** 100 hours

**Functional Requirements:**
- Generate optimal course schedules based on:
  - Student goals (core_first, balanced, light_load)
  - Available course sections and time slots
  - Prerequisite constraints
  - Student preferences (online vs. in-person, preferred class times)
  - Advisor notes and restrictions
- Detect schedule conflicts (time overlaps, capacity limits)
- Minimize gaps between classes (preference option)
- Support lock-in of specific courses (cannot change)
- Multi-objective optimization: balance workload, prerequisites, and preferences

**Optimization Modes:**
1. **core_first**: Prioritize core requirements in early terms, electives later
2. **balanced**: Even distribution of core and electives each term
3. **light_load**: Minimize credits per term (for working students)

**Technical Requirements:**
- Algorithm: Integer Linear Programming (ILP) or constraint satisfaction problem (CSP)
- Library: PuLP (Python) or OR-Tools (Google)
- Performance: Generate schedule for full MSBA curriculum in < 5 seconds
- API endpoint: `/api/v1/students/{student_id}/schedule/optimize`
- Return top 3 alternative schedules (not just best option)

**Constraints to Model:**
- Student has 12 credits < enrollment < 18 credits
- No more than 2 courses per time slot
- Prerequisite must be completed before dependent course
- Max 1 online course per term (student preference)
- Faculty availability (instructor can't teach 2 sections simultaneously)

---

### Feature 4: Advisor Portal
**Priority:** P1 (High)  
**Complexity:** High  
**Estimated Effort:** 80 hours

**Functional Requirements:**
- Student lookup by name/ID/email
- Student profile view (all personal and academic data)
- Manual course assignment (override system recommendations)
- Add/edit student notes (encrypted, audit-logged)
- Create intervention alerts (flag student, reason, follow-up date)
- Batch operations: Assign same courses to multiple students
- Export student plans to PDF/Excel
- Workload dashboard: Assigned students count, meeting schedules
- Prerequisite waiver request interface
- Grade upload & transcript view

**Security Requirements:**
- Role-based access control (RBAC): Advisor, Admin, Department Head
- Audit logging: All changes logged with advisor ID, timestamp, before/after values
- Data access restrictions: Advisor can only see students in their programs
- Session timeout: 30 minutes of inactivity

**Technical Requirements:**
- API endpoints: `/api/v1/advisors/{advisor_id}/students`, `/api/v1/students/{id}/notes`
- Authentication: SSO via CSUEB Active Directory (LDAP)
- Performance: Student lookup in < 200ms (indexed search)

---

### Feature 5: Analytics & Reporting Dashboard
**Priority:** P1 (High)  
**Complexity:** High  
**Estimated Effort:** 70 hours

**Key Reports:**
1. **Program Health**: Total students, avg credits per term, time-to-degree
2. **Course Utilization**: Enrollment vs. capacity, waitlist trends
3. **Student Progress**: Cohort completion rates, GPA distribution
4. **Risk Indicators**: Students behind on prerequisites, at-risk graduation dates
5. **Advisor Metrics**: Advisor workload, student satisfaction scores (optional)

**Visualizations:**
- Line charts: Enrollment trends over time
- Heatmaps: Course demand by term and level
- Funnels: Student progression through program milestones
- Tables: Detailed course enrollment data (exportable)

**Technical Requirements:**
- Data warehouse: Materialized views (nightly refresh)
- API: `/api/v1/analytics/reports/{report_type}`
- Caching: Results cached for 24 hours
- Export: PDF and CSV formats
- Performance: Report generation in < 3 seconds

---

### Feature 6: Transfer Credit Management
**Priority:** P2 (Medium)  
**Complexity:** Medium  
**Estimated Effort:** 50 hours

**Functional Requirements:**
- Import transfer credit transcripts (file upload)
- Manual mapping of transfer course to CSUEB equivalent
- Document storage (encrypted PDF archive)
- Audit trail: Who approved, when, notes
- Display transfer credits on student transcript
- Calculate credit application (to core, elective, concentration)
- Generate transfer credit report per student

**Technical Requirements:**
- File storage: S3 with encryption and access logging
- API: `/api/v1/students/{id}/transfers`, upload endpoint
- Virus scanning: ClamAV integration for uploaded files
- Notification: Advisor alerts when transfer credits applied

---

## Non-Functional Requirements

### Performance

| Metric | Target | Rationale |
|--------|--------|-----------|
| Dashboard load time | < 500ms | User experience |
| API response time (p99) | < 1s | System responsiveness |
| Schedule optimization | < 5s | Complex computation acceptable |
| Database query time (p95) | < 200ms | Query optimization tuning |
| Concurrent users | 500+ | Peak registration period |
| Page render (frontend) | < 2s | Network + compute combined |

### Availability & Reliability

- **Uptime SLA**: 99.5% (max 3.6 hours downtime/month)
- **MTTR** (Mean Time To Recovery): < 15 minutes
- **MTBF** (Mean Time Between Failures): > 720 hours
- **Database failover time**: < 2 minutes (automated)
- **Backup recovery time**: < 1 hour (RTO)
- **Data loss tolerance**: 0 minutes (RPO)

### Security

- **Authentication**: OAuth 2.0 + LDAP integration with CSUEB Active Directory
- **Authorization**: Role-based access control (RBAC) with 4 roles:
  - Student (read own data only)
  - Advisor (read/write student data in assigned program)
  - Admin (full access, can manage system users)
  - Department Head (reporting only)
- **Data encryption**:
  - At rest: AES-256 (AWS KMS)
  - In transit: TLS 1.2+
  - Sensitive fields (grades, notes): Application-level encryption
- **Audit logging**: All data modifications logged to immutable audit table
- **FERPA compliance**: Student data access logged and restricted per regulations
- **Penetration testing**: Quarterly security assessments
- **Dependency scanning**: Weekly vulnerability scans (OWASP Top 10)

### Scalability

- **Horizontal scaling**: Stateless API containers scale via ECS auto-scaling
- **Database scaling**: Read replicas for analytics, connection pooling for concurrent users
- **Caching strategy**: Redis for session data, query results, and course catalogs
- **CDN**: CloudFront for static assets (React bundle, images, CSS)
- **Async processing**: Celery workers for long-running tasks (report generation, exports)
- **Expected growth**: Support 10,000+ students by Year 2 (2x capacity planning)

### Maintainability

- **Code standards**: PEP-8 (Python), Prettier (JavaScript), mypy type hints
- **Test coverage**: ≥ 80% (unit + integration)
- **Documentation**: Automated API docs (Swagger/OpenAPI), inline code comments
- **CI/CD pipeline**: GitHub Actions with automated testing on every PR
- **Database migrations**: Alembic for schema version control
- **Monitoring**: Application Performance Monitoring (APM) via DataDog or NewRelic

### Usability

- **Accessibility**: WCAG 2.1 Level AA compliance
- **Mobile responsiveness**: Tested on iOS 14+ and Android 10+
- **Localization**: Support for English initially, Spanish support in Phase 2
- **User documentation**: In-app tooltips, help sections, video tutorials
- **Error messages**: Clear, actionable error messages (not technical jargon)

---

## Development Roadmap

### Phase 1: MVP (January - May 2026) - 16 weeks
**Deliverables:**
- Database schema with sample data ✓ (Weeks 1-2)
- Backend API (FastAPI) with 70% endpoints implemented (Weeks 3-8)
- React frontend (Dashboard, Planner, basic Advisor UI) (Weeks 5-10)
- Schedule optimizer (initial version, basic constraints) (Weeks 8-12)
- Integration testing & UAT (Weeks 13-15)
- Production deployment & documentation (Week 16)

**Team:** 4 engineers (Backend lead, Frontend lead, DevOps, QA)  
**Success Criteria:** All critical features (P0) deployed and tested

### Phase 2: Enhancements (June - August 2026) - 12 weeks
**Deliverables:**
- Advanced schedule optimizer (multi-objective optimization)
- Analytics dashboard (full reporting suite)
- Transfer credit management
- Email notifications & Banner SIS integration
- Performance optimization (query tuning, caching strategies)

### Phase 3: Production Scale (September 2026+)
**Deliverables:**
- Load testing & capacity planning
- Disaster recovery procedures
- Staff training & documentation
- 24/7 support escalation procedures
- MLOps infrastructure for Phase 4 ML recommendations

---

## Day-by-Day Task Breakdown

### WEEK 1: Project Setup & Infrastructure (Jan 6 - 12, 2026)

#### Day 1 (Monday, Jan 6)
**Theme:** Project Kickoff & Environment Setup

**Backend Team (2 engineers):**
- 9:00 AM: Project kickoff meeting (30 min)
- 9:30 AM: Set up AWS development environment (VPC, security groups, IAM roles)
  - Create dev, staging, prod VPC configurations
  - Set up S3 buckets for logs and backups
  - Configure CloudWatch log groups
  - Estimated time: 2 hours
- 12:00 PM: Lunch
- 1:00 PM: Clone repository and set up local Python environment
  - Install Python 3.11, pip, virtualenv
  - Create requirements.txt with core dependencies (FastAPI, SQLAlchemy, Psycopg2)
  - Set up pre-commit hooks (black, flake8, mypy)
  - Estimated time: 1.5 hours
- 3:00 PM: Configure PostgreSQL development database
  - Local Docker container setup (docker-compose.yml)
  - Connection string configuration
  - Environment variables (.env template)
  - Estimated time: 1 hour
- 4:30 PM: Daily standup & documentation of blockers

**Frontend Team (2 engineers):**
- 9:00 AM: Project kickoff meeting (30 min)
- 9:30 AM: Set up React development environment
  - Node.js 18+, npm, create-react-app or Vite setup
  - Install core dependencies (React Router, Axios, Material-UI or TailwindCSS)
  - Configure ESLint, Prettier, TypeScript
  - Estimated time: 1.5 hours
- 12:00 PM: Lunch
- 1:00 PM: Set up component folder structure
  - `/src/components` (Button, Card, Modal, etc.)
  - `/src/pages` (Dashboard, Planner, Advisor)
  - `/src/services` (API client, hooks)
  - `/src/utils` (helpers, constants)
  - Create 10+ template component files
  - Estimated time: 1.5 hours
- 3:00 PM: Configure API client
  - Create Axios instance with base URL configuration
  - Error interceptor setup
  - Authentication headers
  - Estimated time: 1 hour
- 4:30 PM: Daily standup

**DevOps Engineer (1):**
- 9:00 AM: Project kickoff, infrastructure planning
- 10:00 AM: Create AWS account structure
  - Set up CloudFormation templates for infrastructure
  - Configure terraform workspace structure (dev, staging, prod)
  - Estimated time: 2 hours
- 1:00 PM: Set up CI/CD pipeline (GitHub Actions)
  - Create workflow files (.github/workflows/)
  - Trigger on PR and merge events
  - Configure secrets management
  - Estimated time: 2 hours
- 3:00 PM: Document deployment procedures
- 4:30 PM: Daily standup

**QA Engineer (1):**
- 9:00 AM: Project kickoff, test planning
- 10:00 AM: Create test strategy document
  - Unit test approach (Jest for frontend, pytest for backend)
  - Integration testing approach (Postman/Newman)
  - E2E testing tools (Cypress or Selenium)
  - Estimated time: 1.5 hours
- 12:00 PM: Lunch
- 1:00 PM: Set up testing frameworks
  - Configure pytest with fixtures for database testing
  - Configure Jest for React components
  - Create test templates/helpers
  - Estimated time: 2 hours
- 3:00 PM: Create test tracking spreadsheet (test cases, coverage targets)
- 4:30 PM: Daily standup

---

#### Day 2 (Tuesday, Jan 7)
**Theme:** Schema Implementation & API Project Structure

**Backend Team:**
- 9:00 AM: Code review & standby (shared responsibility)
- 9:30 AM: Create database migration using Alembic
  - Initialize Alembic (`alembic init alembic`)
  - Create env.py configuration
  - Create initial migration file with DDL
  - Test migration up/down
  - Estimated time: 3 hours
- 1:00 PM: Lunch
- 2:00 PM: Create SQLAlchemy models (models.py)
  - Define Program, Course, CourseOffering, TimeSlot models
  - Add relationships and constraints
  - Create model validators
  - Estimated time: 2.5 hours
- 4:30 PM: Create database session management
  - Configure connection pool (pool_size=20)
  - Error handling for connection failures
  - Estimated time: 1 hour
- 5:30 PM: End of day review & documentation

**Frontend Team:**
- 9:00 AM: Design system setup
  - Configure color palette, typography, spacing system
  - Create theme provider (React Context or Material-UI theme)
  - Create 20+ reusable style tokens
  - Estimated time: 2 hours
- 12:00 PM: Lunch
- 1:00 PM: Create base layout components
  - Header (navigation, user menu, logout)
  - Sidebar (program navigation)
  - MainContent wrapper
  - Footer
  - Estimated time: 2 hours
- 3:00 PM: Create form components
  - TextInput, Select, DatePicker, Checkbox, Radio
  - Form wrapper with validation error display
  - Estimated time: 1.5 hours
- 4:30 PM: End of day review

**DevOps Engineer:**
- 9:00 AM: Docker configuration
  - Create Dockerfile for backend (multi-stage build)
  - Create Dockerfile for frontend
  - Create docker-compose.yml for local development
  - Estimated time: 2 hours
- 12:00 PM: Lunch
- 1:00 PM: Set up RDS PostgreSQL instance (AWS)
  - Create DB subnet group
  - Create DB instance (db.t3.small, multi-AZ)
  - Create read replica
  - Configure parameter groups
  - Estimated time: 2 hours
- 3:00 PM: Configure backups and monitoring
  - Enable automated backups (30-day retention)
  - Create CloudWatch alarms for CPU, storage, connections
  - Estimated time: 1 hour
- 4:30 PM: Documentation

**QA Engineer:**
- 9:00 AM: Write backend test templates
  - Create test fixtures for database (session, sample data)
  - Create HTTP client fixtures for API testing
  - Estimated time: 2 hours
- 12:00 PM: Lunch
- 1:00 PM: Write frontend component test templates
  - Create React Testing Library helpers
  - Create mock API client
  - Estimated time: 1.5 hours
- 2:30 PM: Create manual test cases document
  - Smoke tests for each feature
  - Critical path test scenarios
  - Estimated time: 1.5 hours
- 4:30 PM: Documentation

---

#### Day 3 (Wednesday, Jan 8)
**Theme:** API Scaffolding & Initial Endpoints

**Backend Team:**
- 9:00 AM: Create FastAPI project structure
  - Main app.py with FastAPI() initialization
  - Create main.py entry point (uvicorn configuration)
  - Router modules: courses.py, students.py, advisors.py
  - Estimated time: 2 hours
- 12:00 PM: Lunch
- 1:00 PM: Implement authentication/authorization middleware
  - JWT token generation/validation
  - LDAP integration setup (basic)
  - Role-based access control (RBAC) decorator
  - Estimated time: 3 hours
- 4:00 PM: Create error handling & logging
  - Global exception handlers
  - Structured logging (using Python logging)
  - Error response formatting
  - Estimated time: 1 hour
- 5:00 PM: End of day

**Frontend Team:**
- 9:00 AM: Create routing structure
  - React Router setup with routes file
  - Protected routes wrapper (checks authentication)
  - Route guards for role-based pages
  - Estimated time: 1.5 hours
- 12:00 PM: Lunch
- 1:00 PM: Create state management (Context API or Redux)
  - User context (current user, roles)
  - Student context (current student data)
  - Notification context (toast alerts)
  - Create hooks for each context
  - Estimated time: 3 hours
- 4:00 PM: Create login page
  - Form fields (email, password)
  - Form validation (client-side)
  - Connect to dummy backend endpoint
  - Error handling & display
  - Estimated time: 1.5 hours
- 5:30 PM: End of day

**DevOps Engineer:**
- 9:00 AM: Set up monitoring & logging
  - Configure CloudWatch agent for EC2 instances
  - Create CloudWatch dashboard (CPU, memory, network)
  - Set up SNS notifications for critical alerts
  - Estimated time: 2.5 hours
- 12:00 PM: Lunch
- 1:00 PM: Create deployment documentation
  - How to deploy backend (ECS, blue-green)
  - How to deploy frontend (S3 + CloudFront)
  - Rollback procedures
  - Estimated time: 1.5 hours
- 2:30 PM: Set up secret management
  - AWS Secrets Manager for API keys, DB passwords
  - Rotation policies
  - Estimated time: 1.5 hours
- 4:00 PM: Documentation & standup

**QA Engineer:**
- 9:00 AM: Write API endpoint tests (backend)
  - Test GET /api/v1/health
  - Test authentication endpoints
  - Test error responses (401, 403, 500)
  - Estimated time: 2 hours
- 12:00 PM: Lunch
- 1:00 PM: Write component unit tests (frontend)
  - Test Button, TextInput, Select components
  - Test conditional rendering
  - Test event handlers
  - Estimated time: 2 hours
- 3:00 PM: Create test data generators
  - Factories for creating test students, courses
  - Seed script for test database
  - Estimated time: 1 hour
- 4:30 PM: Documentation & standup

---

#### Day 4 (Thursday, Jan 9)
**Theme:** Database Seed Data & Core Courses API

**Backend Team:**
- 9:00 AM: Create seed script for sample data
  - Create programs (BSBA, BABA, MSBA)
  - Create 50+ courses with proper relationships
  - Create 2 terms of course offerings
  - Estimated time: 3 hours
- 12:00 PM: Lunch
- 1:00 PM: Implement Course endpoints (GET)
  - GET /api/v1/courses (list all courses, filterable by department)
  - GET /api/v1/courses/{id} (single course with prerequisites)
  - Query parameters: department, level, term
  - Pagination: limit=50, offset=0
  - Estimated time: 2 hours
- 3:00 PM: Implement Course prerequisites endpoints
  - GET /api/v1/courses/{id}/prerequisites
  - GET /api/v1/courses/{id}/dependents (courses that require this)
  - Estimated time: 1 hour
- 4:30 PM: Code review & testing

**Frontend Team:**
- 9:00 AM: Create Courses page (read-only)
  - Fetch and display list of courses
  - Search/filter by department, level
  - Course detail modal
  - Estimated time: 2.5 hours
- 12:00 PM: Lunch
- 1:00 PM: Create Course card component
  - Display course code, title, credits, prerequisites
  - Show/hide prerequisites in accordion
  - Estimated time: 1.5 hours
- 2:30 PM: Integrate API calls
  - Replace mock data with real API calls
  - Handle loading/error states
  - Implement caching (store courses in context)
  - Estimated time: 1.5 hours
- 4:15 PM: Testing & code review

**DevOps Engineer:**
- 9:00 AM: Configure Redis cache
  - ElastiCache cluster setup (cache.t3.micro for dev)
  - Connection configuration
  - TTL policies
  - Estimated time: 1.5 hours
- 12:00 PM: Lunch
- 1:00 PM: Set up database proxy (RDS Proxy)
  - Connection pooling (max 200 connections)
  - Monitor connections
  - Estimated time: 1.5 hours
- 2:30 PM: Create environment configuration management
  - Separate configs for dev, staging, prod
  - Use AWS Parameter Store for configuration
  - Estimated time: 1.5 hours
- 4:00 PM: Documentation

**QA Engineer:**
- 9:00 AM: Test database seed data
  - Verify all programs inserted correctly
  - Verify all courses inserted correctly
  - Verify relationships (prerequisites, course_offerings)
  - Estimated time: 1.5 hours
- 12:00 PM: Lunch
- 1:00 PM: Write API integration tests
  - Test GET /api/v1/courses
  - Test filtering by department, level
  - Test pagination
  - Estimated time: 2 hours
- 3:00 PM: Write frontend integration tests
  - Test course list page rendering
  - Test search functionality
  - Test course detail modal
  - Estimated time: 1 hour
- 4:30 PM: Test case documentation

---

#### Day 5 (Friday, Jan 10)
**Theme:** Week Wrap-up, Testing, Code Review

**Backend Team:**
- 9:00 AM: Code review of all committed code (backend team members review each other)
  - Check for PEP-8 compliance
  - Verify error handling
  - Check test coverage
  - Estimated time: 1.5 hours
- 12:00 PM: Lunch
- 1:00 PM: Fix code review issues
  - Refactor identified problems
  - Add missing error handling
  - Improve test coverage
  - Estimated time: 2 hours
- 3:00 PM: Write integration test suite
  - Test database migrations
  - Test API endpoint chains
  - Estimated time: 1 hour
- 4:00 PM: Weekly team sync, documentation

**Frontend Team:**
- 9:00 AM: Code review of all committed code
  - Check React best practices
  - Verify accessibility (WCAG)
  - Check component re-usability
  - Estimated time: 1.5 hours
- 12:00 PM: Lunch
- 1:00 PM: Accessibility audit
  - Run axe-core accessibility scanner
  - Fix contrast issues
  - Add ARIA labels
  - Estimated time: 1 hour
- 2:00 PM: Performance audit
  - Check bundle size
  - Analyze component re-render issues
  - Optimize images if needed
  - Estimated time: 1 hour
- 3:00 PM: Fix identified issues
  - Refactor components
  - Optimize hooks
  - Estimated time: 1 hour
- 4:00 PM: Weekly team sync

**DevOps Engineer:**
- 9:00 AM: Verify all infrastructure is in place
  - Test RDS connectivity
  - Test Redis connectivity
  - Test CloudWatch monitoring
  - Estimated time: 1 hour
- 12:00 PM: Lunch
- 1:00 PM: Create runbook documentation
  - How to scale infrastructure
  - How to troubleshoot common issues
  - Recovery procedures
  - Estimated time: 2 hours
- 3:00 PM: Test disaster recovery
  - Backup restoration procedure
  - Database failover testing
  - Estimated time: 1 hour
- 4:00 PM: Weekly sync & documentation

**QA Engineer:**
- 9:00 AM: Weekly test summary
  - Calculate code coverage (target: 60% by end of week 1)
  - Document test results
  - Identify gaps
  - Estimated time: 1 hour
- 12:00 PM: Lunch
- 1:00 PM: Create comprehensive test report
  - Features tested
  - Bugs found (log in Jira)
  - Test execution times
  - Estimated time: 1.5 hours
- 2:30 PM: Prioritize found issues
  - Critical (blocking): Must fix before Week 2
  - High: Fix in Week 2
  - Medium: Backlog for Phase 2
  - Estimated time: 0.5 hours
- 3:00 PM: Create next week's test plan
- 4:00 PM: Weekly team sync

**All Teams:**
- 4:30 PM: Weekly retrospective (30 min)
  - What went well?
  - What was challenging?
  - What to improve next week?
- 5:00 PM: End of week

**Week 1 Summary:**
- ✓ Infrastructure fully provisioned
- ✓ Development environments ready
- ✓ Database schema created and seeded
- ✓ Initial API endpoints working (Courses)
- ✓ Login page and basic routing on frontend
- ✓ CI/CD pipeline functional
- ✓ 60%+ test coverage target met

**Metrics:**
- Backend: 5 endpoints implemented
- Frontend: 3 pages scaffolded, 15+ components created
- Infrastructure: AWS + Docker fully configured
- Tests: 40+ unit tests written

---

### WEEK 2: Student API & Dashboard (Jan 13 - 19, 2026)

#### Day 6 (Monday, Jan 13)
**Theme:** Student Management APIs

**Backend Team:**
- 9:00 AM: Morning standup
- 9:30 AM: Implement Student endpoints (GET)
  - GET /api/v1/students/{id} (full student profile)
  - GET /api/v1/students/{id}/enrollments (course history)
  - GET /api/v1/students/{id}/progress (degree progress summary)
  - Estimated time: 3 hours
- 1:00 PM: Lunch
- 2:00 PM: Add query parameters and filtering
  - Filter enrollments by term, status
  - Pagination for large enrollment histories
  - Estimated time: 1 hour
- 3:00 PM: Create service layer for business logic
  - StudentService class (encapsulate queries)
  - EnrollmentService class
  - Estimated time: 1.5 hours
- 4:30 PM: Code review & testing

**Frontend Team:**
- 9:00 AM: Morning standup
- 9:30 AM: Design Student Dashboard page
  - Wireframe layout
  - Design data visualization (progress bar, charts)
  - Estimated time: 1.5 hours
- 12:00 PM: Lunch
- 1:00 PM: Create dashboard components
  - StudentProfile card (name, program, graduation date)
  - ProgressSummary card (credits earned vs. required)
  - CourseHistory table (all enrollments)
  - Estimated time: 2.5 hours
- 4:00 PM: Integrate with API
  - Fetch student data via GET /api/v1/students/{id}
  - Handle loading & error states
  - Estimated time: 1 hour

**DevOps Engineer:**
- 9:00 AM: Set up local development environment for other team members
  - Document setup process
  - Troubleshoot issues
  - Estimated time: 2 hours
- 12:00 PM: Lunch
- 1:00 PM: Configure environment-specific configurations
  - .env.development, .env.staging, .env.production
  - Database connection strings per environment
  - API base URLs
  - Estimated time: 1 hour
- 2:00 PM: Set up ECS container definitions
  - Task definitions for backend, frontend, worker
  - Resource limits (CPU, memory)
  - Log router configuration
  - Estimated time: 2 hours

**QA Engineer:**
- 9:00 AM: Create test cases for Student APIs
  - GET /api/v1/students/{id}
  - Verify all student fields
  - Test permissions (student can only see own data, advisor can see assigned students)
  - Estimated time: 2 hours
- 12:00 PM: Lunch
- 1:00 PM: Write frontend tests for Dashboard
  - Test StudentProfile component rendering
  - Test ProgressSummary calculations
  - Test course history table
  - Estimated time: 2 hours
- 3:00 PM: Manual testing
  - Create 5 test students with different scenarios
  - Test edge cases
  - Estimated time: 1 hour

---

#### Day 7 (Tuesday, Jan 14)
**Theme:** Prerequisite Validation Engine

**Backend Team:**
- 9:00 AM: Morning standup
- 9:30 AM: Implement prerequisite graph algorithm
  - Create PrerequisiteValidator class
  - Implement DFS (depth-first search) for prerequisite chains
  - Handle co-requisites
  - Estimated time: 3 hours
- 1:00 PM: Lunch
- 2:00 PM: Implement prerequisite check endpoints
  - POST /api/v1/courses/{id}/prerequisites/check (check if student can take)
  - GET /api/v1/students/{id}/prerequisites/status (show all prereq statuses)
  - Estimated time: 2 hours
- 4:00 PM: Add caching for prerequisites
  - Cache prerequisite trees in Redis (1-hour TTL)
  - Estimated time: 1 hour
- 5:00 PM: Testing & documentation

**Frontend Team:**
- 9:00 AM: Create prerequisite visualization component
  - Display prerequisite dependency graph
  - Show completed vs. pending prerequisites
  - Highlight can/cannot take course based on completion
  - Estimated time: 2.5 hours
- 12:00 PM: Lunch
- 1:00 PM: Create prerequisites info page
  - Search for course
  - Show prerequisites + dependents
  - Visual tree/graph representation
  - Estimated time: 2 hours
- 3:00 PM: Integrate with API
  - Fetch prerequisite data
  - Handle edge cases (no prerequisites)
  - Estimated time: 1 hour
- 4:30 PM: Testing & code review

**DevOps Engineer:**
- 9:00 AM: Set up container registry (Amazon ECR)
  - Create repositories for backend, frontend, worker
  - Configure image scanning (vulnerability detection)
  - Set up automated cleanup (old images)
  - Estimated time: 1.5 hours
- 12:00 PM: Lunch
- 1:00 PM: Create deployment pipelines
  - Build backend Docker image
  - Push to ECR
  - Deploy to ECS (dev environment)
  - Estimated time: 2.5 hours
- 3:30 PM: Test deployment process
  - Deploy manually to verify
  - Document any issues
  - Estimated time: 1 hour

**QA Engineer:**
- 9:00 AM: Write tests for prerequisite validation
  - Test single prerequisite (ACCT215 requires ACCT210)
  - Test prerequisite chains (ACCT320 requires ACCT215 requires ACCT210)
  - Test co-requisites
  - Test transfer credits satisfy prerequisites
  - Estimated time: 2.5 hours
- 12:00 PM: Lunch
- 1:00 PM: Write frontend tests for prerequisite components
  - Test prerequisite graph rendering
  - Test course recommendation based on prerequisites
  - Estimated time: 1.5 hours
- 2:30 PM: Performance testing
  - Test prerequisite check with 100+ prerequisites
  - Measure response time
  - Estimated time: 1 hour
- 3:30 PM: Documentation

---

#### Day 8 (Wednesday, Jan 15)
**Theme:** Enrollment Management & Status Tracking

**Backend Team:**
- 9:00 AM: Morning standup
- 9:30 AM: Implement enrollment endpoints
  - POST /api/v1/students/{id}/enrollments (create enrollment)
  - PUT /api/v1/students/{id}/enrollments/{course_id} (update status)
  - DELETE /api/v1/students/{id}/enrollments/{course_id} (drop course)
  - Estimated time: 3 hours
- 1:00 PM: Lunch
- 2:00 PM: Add business logic
  - Validate prerequisites before enrollment
  - Check course capacity
  - Prevent duplicate enrollments
  - Update student progress automatically
  - Estimated time: 2 hours
- 4:00 PM: Add audit logging
  - Log all enrollment changes
  - Include who made change, when, what changed
  - Estimated time: 1 hour
- 5:00 PM: Testing & documentation

**Frontend Team:**
- 9:00 AM: Create course enrollment interface
  - Search for available courses
  - Display course details (schedule, capacity)
  - Show prerequisite status (can/cannot enroll)
  - Estimated time: 2 hours
- 12:00 PM: Lunch
- 1:00 PM: Create enrollment form
  - Term selector (dropdown)
  - Course selector (search/dropdown)
  - Confirmation modal
  - Success/error messages
  - Estimated time: 2 hours
- 3:00 PM: Create enrollment management page
  - View current enrollments
  - Drop courses (with confirmation)
  - Change enrollment status (plan → in_progress)
  - Estimated time: 1.5 hours
- 4:30 PM: Testing & code review

**DevOps Engineer:**
- 9:00 AM: Configure load balancer
  - Create Application Load Balancer (ALB)
  - Configure target groups
  - Set health check paths
  - Estimated time: 1.5 hours
- 12:00 PM: Lunch
- 1:00 PM: Set up auto-scaling policies
  - CPU-based scaling rules (scale up > 70% CPU)
  - Time-based scaling (increase capacity before registration)
  - Estimated time: 1.5 hours
- 2:30 PM: Configure WAF (Web Application Firewall)
  - Rate limiting rules (prevent abuse)
  - SQL injection prevention
  - XSS protection
  - Estimated time: 1.5 hours
- 4:00 PM: Testing & documentation

**QA Engineer:**
- 9:00 AM: Write enrollment tests
  - Test creating new enrollment (happy path)
  - Test preventing duplicate enrollment
  - Test prerequisite validation on enrollment
  - Test capacity checking
  - Estimated time: 2 hours
- 12:00 PM: Lunch
- 1:00 PM: Test enrollment UI
  - Test search functionality
  - Test prerequisite status display
  - Test enrollment form validation
  - Test success/error messages
  - Estimated time: 2 hours
- 3:00 PM: Test enrollment status transitions
  - planned → in_progress → completed
  - planned → cancelled
  - Test grade entry on completion
  - Estimated time: 1 hour
- 4:30 PM: Documentation

---

#### Day 9 (Thursday, Jan 16)
**Theme:** Program Requirements & Concentration Management

**Backend Team:**
- 9:00 AM: Morning standup
- 9:30 AM: Implement program endpoints
  - GET /api/v1/programs (list all programs)
  - GET /api/v1/programs/{id} (program with requirements)
  - GET /api/v1/programs/{id}/requirements (core + elective breakdown)
  - Estimated time: 2 hours
- 12:00 PM: Lunch
- 1:00 PM: Implement concentration endpoints
  - GET /api/v1/programs/{id}/concentrations
  - POST /api/v1/students/{id}/concentration (set concentration)
  - Estimated time: 1.5 hours
- 2:30 PM: Create degree audit service
  - Calculate remaining courses needed
  - Identify completed core courses
  - Count electives completed
  - Estimate time to graduation
  - Estimated time: 2 hours
- 4:30 PM: Testing & code review

**Frontend Team:**
- 9:00 AM: Create program requirements page
  - Show all programs (BSBA, BABA, MSBA)
  - Program details (total credits, description)
  - Requirements breakdown (core courses, electives, concentrations)
  - Estimated time: 2.5 hours
- 12:00 PM: Lunch
- 1:00 PM: Create concentration selector component
  - Show available concentrations for program
  - Allow changing concentration
  - Show how concentration affects requirements
  - Estimated time: 1.5 hours
- 2:30 PM: Create degree audit display
  - Show remaining courses needed
  - Show which concentrations are satisfied
  - Show credits earned vs. required
  - Estimated time: 1.5 hours
- 4:30 PM: Testing & code review

**DevOps Engineer:**
- 9:00 AM: Set up database read replicas
  - Create read replica for analytics queries
  - Configure read replica in separate AZ
  - Test failover to read replica
  - Estimated time: 2 hours
- 12:00 PM: Lunch
- 1:00 PM: Set up query monitoring
  - Enable RDS Enhanced Monitoring
  - Create alarms for slow queries
  - Set up query logs
  - Estimated time: 1.5 hours
- 2:30 PM: Create backup verification process
  - Test automated backups
  - Restore from backup to test environment
  - Verify data integrity
  - Estimated time: 1.5 hours
- 4:00 PM: Documentation

**QA Engineer:**
- 9:00 AM: Write tests for program requirements
  - Test program data returned correctly
  - Test concentration selector logic
  - Test degree audit calculations
  - Estimated time: 2 hours
- 12:00 PM: Lunch
- 1:00 PM: Test frontend program display
  - Test program list rendering
  - Test requirements breakdown display
  - Test concentration selector
  - Estimated time: 1.5 hours
- 2:30 PM: Test edge cases
  - Student with transfer credits
  - Student changing concentration
  - Student nearing graduation
  - Estimated time: 1.5 hours
- 4:00 PM: Documentation & reporting

---

#### Day 10 (Friday, Jan 17)
**Theme:** Week 2 Wrap-up, Integration Testing

**All Teams:**
- 9:00 AM: Code review of all Week 2 commits
  - Backend team reviews backend PRs
  - Frontend team reviews frontend PRs
  - DevOps reviews infrastructure PRs
  - QA creates test summary
  - Estimated time: 2 hours

- 12:00 PM: Lunch

- 1:00 PM: Integration testing across features
  - Test student login → view dashboard → check prerequisites → enroll in course
  - Test prerequisite validation in enrollment flow
  - Test program requirements calculation
  - Estimated time: 2 hours

- 3:00 PM: Performance testing
  - Load test: 100 concurrent users
  - Measure API response times
  - Measure database query times
  - Identify bottlenecks
  - Estimated time: 1 hour

- 4:00 PM: Weekly retrospective & planning
  - Review Week 2 accomplishments
  - Discuss challenges
  - Plan Week 3 (Schedule Optimizer)

**Week 2 Summary:**
- ✓ Student API fully functional
- ✓ Dashboard displays student progress
- ✓ Prerequisite validation working
- ✓ Enrollment management complete
- ✓ Program requirements tracking
- ✓ 70%+ test coverage

**Metrics:**
- Backend: 15+ new endpoints implemented
- Frontend: 5 new pages, 25+ components
- Tests: 80+ new tests written
- Performance: API avg response time < 400ms

---

### WEEKS 3-4: Schedule Optimizer & Advisor Portal (Jan 20 - Feb 2)

**Day 11-15 (Week 3): Schedule Optimizer**
- Implement constraint satisfaction problem (CSP) solver
- Create optimization modes (core_first, balanced, light_load)
- Build schedule conflict detection
- Test with 100+ complex scenarios
- Create what-if scenario UI on frontend

**Day 16-20 (Week 4): Advisor Portal**
- Implement advisor authentication (LDAP/AD integration)
- Create student lookup API
- Build advisor dashboard (assigned students, workload)
- Implement manual course assignment (override system)
- Create notes/intervention tracking
- Add audit logging for all advisor actions

**Estimated Completion:** End of Week 4 (Feb 2, 2026)

---

### WEEKS 5-8: Analytics, Testing, Deployment (Feb 3 - Mar 2)

**Week 5-6: Analytics Dashboard**
- Implement materialized views for reporting
- Create analytical queries (course utilization, student progress trends)
- Build React charts (Line, Heatmap, Funnel)
- Set up nightly data refresh jobs

**Week 7: Performance Optimization & Load Testing**
- Database query optimization (query plans, indexes)
- Redis caching strategy review
- Frontend bundle size optimization
- Load testing: Target 500 concurrent users
- Stress testing: Identify failure points

**Week 8: UAT, Bug Fixes, Documentation**
- User Acceptance Testing with advisors and students
- Bug prioritization and fixing
- Create user documentation
- Create API documentation (Swagger/OpenAPI)
- Training materials for advisors

---

### WEEKS 9-16: Production Deployment & Final Testing (Mar 3 - May 4)

**Week 9-12: Production Hardening**
- Security penetration testing
- FERPA compliance audit
- Disaster recovery drills
- Create support documentation
- Set up 24/7 monitoring dashboards

**Week 13-15: Staged Rollout**
- Deploy to staging environment (production replica)
- Full UAT cycle in staging
- Load testing in staging with production data volumes
- Final bug fixes

**Week 16: Production Launch**
- Pre-launch checklist verification
- Deploy to production
- Monitor closely for first week
- Create incident response procedures

---

## Production Deployment Checklist

### Pre-Deployment Verification

**Database:**
- [ ] Database schema matches current version
- [ ] All indexes created
- [ ] Replication to read replica verified working
- [ ] Backups running on schedule
- [ ] Backup restoration test successful
- [ ] Connection pooling configured (PgBouncer/RDS Proxy)
- [ ] SSL/TLS enabled for all connections
- [ ] Row-level security (RLS) enabled for student data
- [ ] Audit logging table created and tested

**Backend API:**
- [ ] All endpoints tested and documented
- [ ] Authentication/authorization working for all roles
- [ ] Rate limiting configured (100 requests/min per IP)
- [ ] Error handling complete (no generic 500 errors)
- [ ] Logging structured and centralized (CloudWatch)
- [ ] Health check endpoint responding
- [ ] Graceful shutdown implemented
- [ ] Load test passed (500+ concurrent users)
- [ ] Dependency vulnerabilities scanned (no critical/high)
- [ ] API keys and secrets in AWS Secrets Manager (not in code)

**Frontend Application:**
- [ ] Bundle size < 500KB (gzipped)
- [ ] Lighthouse score > 90 (performance, accessibility, best practices)
- [ ] All pages responsive (mobile, tablet, desktop)
- [ ] Accessibility compliance (WCAG 2.1 AA)
- [ ] No console errors or warnings
- [ ] All API endpoints mocked/working in production
- [ ] Error boundary implemented
- [ ] Session timeout working
- [ ] Logout clears all sensitive data

**Infrastructure:**
- [ ] Load balancer configured and tested
- [ ] Auto-scaling policies configured
- [ ] SSL/TLS certificate valid and renewed
- [ ] VPC security groups configured correctly
- [ ] NAT Gateway working for private subnets
- [ ] CloudFront CDN configured for static assets
- [ ] Route 53 health checks configured
- [ ] WAF rules enabled (rate limiting, bot protection)

**Monitoring & Alerts:**
- [ ] CloudWatch dashboards created
- [ ] Alarms configured (CPU, memory, disk, error rates)
- [ ] SNS notifications to on-call team
- [ ] Log aggregation working
- [ ] APM (DataDog/NewRelic) configured
- [ ] Distributed tracing (X-Ray) enabled
- [ ] Security group audit logging enabled

**Documentation & Runbooks:**
- [ ] Deployment procedure documented
- [ ] Rollback procedure documented
- [ ] Incident response procedures documented
- [ ] On-call runbooks created (common issues)
- [ ] API documentation (Swagger) updated
- [ ] User documentation completed and reviewed
- [ ] FAQ document created

**Security & Compliance:**
- [ ] FERPA compliance checklist completed
- [ ] Data encryption audit passed
- [ ] Access control audit passed
- [ ] Penetration testing completed (no critical findings)
- [ ] Security headers configured (CSP, X-Frame-Options, etc.)
- [ ] HTTPS enforced everywhere (no HTTP)
- [ ] CORS configured correctly
- [ ] SQL injection prevention verified (parameterized queries)

**Testing:**
- [ ] Unit test coverage ≥ 80%
- [ ] Integration tests passed
- [ ] E2E smoke tests passed
- [ ] Performance test baseline established
- [ ] Load test passed (500 concurrent users)
- [ ] Accessibility audit passed
- [ ] Security scanning passed

### Go-Live Procedures

**Day Before Launch:**
- Final full system test (all features)
- Database backup and verification
- Team availability confirmation (24/7 for first week)
- Communication templates prepared

**Launch Day:**
- 8:00 AM: Final database backup
- 9:00 AM: Deploy to production
- 9:30 AM: Verify all systems operational
- 10:00 AM: Notify advisors (system now live)
- 10:00 AM - 10:00 PM: Continuous monitoring
- Team on-call for any issues

**Post-Launch (First Week):**
- Increased monitoring frequency (5-minute checks)
- Daily status meetings
- Bug triage and hot-fixes
- User feedback collection
- Performance baselines established

---

## Success Metrics

### System Performance Metrics

| Metric | Target | Current (Week 1) | Status |
|--------|--------|------------------|--------|
| API Response Time (p95) | < 500ms | N/A | Planning |
| Dashboard Load Time | < 2s | N/A | Planning |
| Database Query Time (p95) | < 200ms | N/A | Planning |
| API Uptime | 99.5% | N/A | Planning |
| Schedule Optimizer Runtime | < 5s | N/A | Planning |
| Prerequisite Check Time | < 100ms | N/A | Planning |

### User Adoption Metrics

| Metric | Target (Year 1) | Target (Year 2) |
|--------|---|---|
| Total Students Using System | 2,500 | 5,000 |
| Advisors Using System | 20 | 30 |
| Daily Active Users | 1,000 | 2,500 |
| Feature Adoption: Course Planner | 60% | 80% |
| Feature Adoption: Dashboard | 75% | 90% |
| Feature Adoption: Prerequisites Viewer | 40% | 60% |

### Business Metrics

| Metric | Target | Impact |
|--------|--------|--------|
| Avg Advisor Meeting Time Reduced | 40% | Frees up advisor time for 1:1 mentoring |
| Student Time to Degree Improved | 10% faster | Reduce time-to-graduation by ~0.5 semester |
| Prerequisite Violations Prevented | 95% | Catch incorrect enrollments before registration |
| First-Time Enrollment Success | 90% | Reduce dropped/swapped courses |
| Student Satisfaction Score | 4.2/5.0 | Target from post-launch survey |

### Technical Debt Metrics

| Metric | Baseline | Target (Year 1) |
|--------|----------|---|
| Code Test Coverage | 70% | 85% |
| Critical Vulnerabilities | 0 | 0 |
| Mean Time to Incident Resolution | < 30 min | < 15 min |
| Automated Test Pass Rate | > 95% | > 98% |

---

## Appendix: Technology Stack Details

### Backend
- **Framework:** FastAPI 0.104+
- **ORM:** SQLAlchemy 2.0+
- **Database Driver:** Psycopg2 (PostgreSQL)
- **Authentication:** JWT + LDAP
- **Async Task Queue:** Celery with Redis broker
- **Caching:** Redis 7.0+
- **API Documentation:** Swagger/OpenAPI
- **Testing:** pytest, pytest-asyncio, httpx
- **Code Quality:** black, flake8, mypy, pylint

### Frontend
- **Framework:** React 18+
- **Build Tool:** Vite or create-react-app
- **Language:** TypeScript (optional, JavaScript for MVP)
- **Routing:** React Router 6+
- **State Management:** Context API or Redux
- **UI Components:** Material-UI, TailwindCSS, or custom
- **HTTP Client:** Axios
- **Charts:** Recharts or Chart.js
- **Testing:** Jest, React Testing Library, Cypress (E2E)
- **Code Quality:** ESLint, Prettier

### Database
- **Primary:** PostgreSQL 14+ (RDS)
- **Replication:** Multi-AZ with read replicas
- **Backup:** AWS Backup, automated snapshots
- **Connection Pool:** RDS Proxy or PgBouncer

### Infrastructure & DevOps
- **Cloud Platform:** AWS (VPC, ECS, RDS, S3, CloudFront, etc.)
- **Containerization:** Docker
- **Orchestration:** ECS (Fargate)
- **Load Balancing:** Application Load Balancer
- **Security:** AWS WAF, CloudGuard
- **Monitoring:** CloudWatch, DataDog (optional)
- **CI/CD:** GitHub Actions
- **IaC:** Terraform or CloudFormation

### Security & Compliance
- **Authentication:** OAuth 2.0, LDAP/Active Directory
- **Authorization:** Role-Based Access Control (RBAC)
- **Data Encryption:** AES-256 (at rest), TLS 1.2+ (in transit)
- **Secret Management:** AWS Secrets Manager
- **Compliance:** FERPA, SOC 2 (target for Year 2)

---

**Document Approved By:**
- Project Manager: _______________
- Technical Lead: _______________
- Product Owner: _______________

**Last Updated:** January 6, 2026  
**Next Review:** February 3, 2026 (Week 5)

---

*This document is the single source of truth for the CSUEB Course Recommender System. All changes must be documented with version history and approval.*
