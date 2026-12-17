-- VolunteerHub - Database Schema (SQLite)
-- Data Tier of the 3-Tier Architecture (Stage 2 ER Diagram)
-- 4 tables: Users, Opportunities, Registrations, HoursRecords

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS HoursRecords;
DROP TABLE IF EXISTS Registrations;
DROP TABLE IF EXISTS Opportunities;
DROP TABLE IF EXISTS Users;

-- Users: Student, Supervisor, Admin (accounts are pre-loaded for the MVP)
CREATE TABLE Users (
    user_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name      TEXT    NOT NULL,
    university_id  TEXT    NOT NULL UNIQUE,
    email          TEXT    NOT NULL UNIQUE,
    password_hash  TEXT    NOT NULL,
    role           TEXT    NOT NULL CHECK (role IN ('Student', 'Supervisor', 'Admin'))
);

-- Opportunities: created by an Admin, supervised by one Supervisor
CREATE TABLE Opportunities (
    opportunity_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title          TEXT    NOT NULL,
    description    TEXT,
    location       TEXT    NOT NULL,
    date           TEXT    NOT NULL,                              -- YYYY-MM-DD
    hours_value    REAL    NOT NULL CHECK (hours_value > 0),
    capacity       INTEGER NOT NULL CHECK (capacity > 0),
    supervisor_id  INTEGER NOT NULL REFERENCES Users(user_id),
    created_by     INTEGER NOT NULL REFERENCES Users(user_id),
    status         TEXT    NOT NULL DEFAULT 'Open'
                           CHECK (status IN ('Open', 'Full', 'Closed'))
);

-- Registrations: resolves the N:M relationship Student <-> Opportunity
CREATE TABLE Registrations (
    registration_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id      INTEGER NOT NULL REFERENCES Users(user_id),
    opportunity_id  INTEGER NOT NULL REFERENCES Opportunities(opportunity_id) ON DELETE CASCADE,
    status          TEXT    NOT NULL DEFAULT 'Registered'
                            CHECK (status IN ('Registered', 'Cancelled', 'Completed')),
    created_at      TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (student_id, opportunity_id)                            -- no duplicate signup (NFR-4)
);

-- HoursRecords: at most one hours record per registration (1 : 0..1)
CREATE TABLE HoursRecords (
    record_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    registration_id INTEGER NOT NULL UNIQUE
                            REFERENCES Registrations(registration_id) ON DELETE CASCADE,
    hours_claimed   REAL    NOT NULL CHECK (hours_claimed > 0),
    status          TEXT    NOT NULL DEFAULT 'Submitted'
                            CHECK (status IN ('Submitted', 'Approved', 'Rejected')),
    reviewed_by     INTEGER REFERENCES Users(user_id),
    reviewed_at     TEXT
);

CREATE INDEX idx_opportunities_date   ON Opportunities(date);
CREATE INDEX idx_registrations_student ON Registrations(student_id);
