-- Programs table
CREATE TABLE IF NOT EXISTS programs (
    id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    level VARCHAR(10) NOT NULL CHECK (level IN ('UG', 'GR')),
    total_credits INTEGER NOT NULL CHECK (total_credits > 0),
    concentration_required BOOLEAN DEFAULT TRUE,
    catalog_year VARCHAR(20),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Courses table
CREATE TABLE IF NOT EXISTS courses (
    id VARCHAR(20) PRIMARY KEY,
    code VARCHAR(20) NOT NULL UNIQUE,
    title VARCHAR(255) NOT NULL,
    credits INTEGER DEFAULT 3 CHECK (credits > 0),
    level VARCHAR(10) NOT NULL CHECK (level IN ('UG', 'GR')),
    department VARCHAR(10) NOT NULL,
    description TEXT,
    units_earned INTEGER DEFAULT 3,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Index for courses
CREATE INDEX IF NOT EXISTS idx_courses_department ON courses(department);
CREATE INDEX IF NOT EXISTS idx_courses_level ON courses(level);

-- Prerequisites table (Self-referencing Many-to-Many)
CREATE TABLE IF NOT EXISTS prerequisites (
    course_id VARCHAR(20) REFERENCES courses(id),
    prereq_id VARCHAR(20) REFERENCES courses(id),
    PRIMARY KEY (course_id, prereq_id),
    CHECK (course_id != prereq_id)
);

-- Course Offerings table
CREATE TABLE IF NOT EXISTS course_offerings (
    id SERIAL PRIMARY KEY,
    course_id VARCHAR(20) REFERENCES courses(id) ON DELETE CASCADE,
    term VARCHAR(20) NOT NULL,
    sections_count INTEGER DEFAULT 1,
    capacity INTEGER DEFAULT 30,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(course_id, term)
);

-- Time Slots table
CREATE TABLE IF NOT EXISTS time_slots (
    id VARCHAR(50) PRIMARY KEY, -- e.g. 'ACCT210-01'
    course_id VARCHAR(20) REFERENCES courses(id) ON DELETE CASCADE,
    section INTEGER NOT NULL,
    day_pattern VARCHAR(10) CHECK (day_pattern IN ('MWF', 'TTh', 'MW', 'TR', 'Online')),
    start_time FLOAT, -- 13.5 = 13:30
    end_time FLOAT,
    room_code VARCHAR(20),
    instructor_name VARCHAR(100),
    capacity INTEGER DEFAULT 30
);

CREATE INDEX IF NOT EXISTS idx_timeslots_course_id ON time_slots(course_id);

-- Program Courses (Junction table with metadata)
CREATE TABLE IF NOT EXISTS program_courses (
    program_id VARCHAR(20) REFERENCES programs(id) ON DELETE CASCADE,
    course_id VARCHAR(20) REFERENCES courses(id) ON DELETE CASCADE,
    type VARCHAR(20) NOT NULL CHECK (type IN ('core', 'elective')),
    concentration_id VARCHAR(50), -- Nullable, or specific concentration name
    min_in_concentration INTEGER DEFAULT 0,
    is_required BOOLEAN DEFAULT TRUE,
    PRIMARY KEY (program_id, course_id, type, concentration_id)
);

-- Students table
CREATE TABLE IF NOT EXISTS students (
    id VARCHAR(50) PRIMARY KEY, -- NetID
    name VARCHAR(255) NOT NULL,
    program_id VARCHAR(20) REFERENCES programs(id),
    concentration_id VARCHAR(50),
    start_term VARCHAR(20) NOT NULL,
    expected_graduation VARCHAR(20),
    email VARCHAR(255),
    phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Student Enrollments
CREATE TABLE IF NOT EXISTS student_enrollments (
    student_id VARCHAR(50) REFERENCES students(id) ON DELETE CASCADE,
    course_id VARCHAR(20) REFERENCES courses(id) ON DELETE RESTRICT,
    term VARCHAR(20) NOT NULL,
    status VARCHAR(20) NOT NULL CHECK (status IN ('completed', 'in_progress', 'planned')),
    grade VARCHAR(5),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (student_id, course_id, term)
);

CREATE INDEX IF NOT EXISTS idx_enrollments_student ON student_enrollments(student_id);

-- Student Transfers
CREATE TABLE IF NOT EXISTS student_transfers (
    id SERIAL PRIMARY KEY,
    student_id VARCHAR(50) REFERENCES students(id) ON DELETE CASCADE,
    course_id VARCHAR(20) REFERENCES courses(id), -- Nullable if generic credit
    source_institution VARCHAR(255),
    credits INTEGER NOT NULL,
    applied_to VARCHAR(50), -- e.g. 'core', 'elective'
    description TEXT,
    approved_by_advisor VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Student Goals (Optimization preferences)
CREATE TABLE IF NOT EXISTS student_goals (
    id SERIAL PRIMARY KEY,
    student_id VARCHAR(50) REFERENCES students(id) ON DELETE CASCADE,
    target_term VARCHAR(20) NOT NULL,
    goal_mode VARCHAR(20) NOT NULL CHECK (goal_mode IN ('core_first', 'balanced', 'light_load')),
    max_credits INTEGER CHECK (max_credits BETWEEN 9 AND 18),
    prefer_online BOOLEAN DEFAULT FALSE,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(student_id, target_term, goal_mode)
);
