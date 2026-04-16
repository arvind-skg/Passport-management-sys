-- PostgreSQL Passport Management System Schema

-- Create ENUM types
CREATE TYPE passport_type AS ENUM ('Fresh', 'Renewal', 'Tatkal');
CREATE TYPE application_status AS ENUM ('Submitted', 'Under Verification', 'Verified', 'Processing', 'Ready for Issuance', 'Rejected');
CREATE TYPE document_status AS ENUM ('Pending', 'Approved', 'Rejected');

-- Passport Seva Office (PSO) Table
CREATE TABLE pso (
    pso_id SERIAL PRIMARY KEY,
    pso_name VARCHAR(100) NOT NULL,
    pso_location VARCHAR(100) NOT NULL,
    pso_address TEXT NOT NULL,
    contact_phone VARCHAR(15),
    contact_email VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Officer Table
CREATE TABLE officer (
    officer_id SERIAL PRIMARY KEY,
    officer_name VARCHAR(100) NOT NULL,
    designation VARCHAR(50) NOT NULL,
    pso_id INT NOT NULL,
    current_workload INT DEFAULT 0,
    max_capacity INT DEFAULT 50,
    email VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (pso_id) REFERENCES pso(pso_id) ON DELETE CASCADE
);

-- Applicant Table
CREATE TABLE applicant (
    applicant_id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    date_of_birth DATE NOT NULL,
    gender VARCHAR(10),
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(15),
    aadhar_number VARCHAR(12) UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Address Table
CREATE TABLE address (
    address_id SERIAL PRIMARY KEY,
    applicant_id INT NOT NULL,
    address_type VARCHAR(20), -- 'Permanent', 'Residential'
    street_address TEXT NOT NULL,
    city VARCHAR(50) NOT NULL,
    state VARCHAR(50) NOT NULL,
    postal_code VARCHAR(10),
    country VARCHAR(50) DEFAULT 'India',
    FOREIGN KEY (applicant_id) REFERENCES applicant(applicant_id) ON DELETE CASCADE
);

-- Application Table
CREATE TABLE application (
    application_id SERIAL PRIMARY KEY,
    applicant_id INT NOT NULL,
    passport_type passport_type NOT NULL,
    application_status application_status DEFAULT 'Submitted',
    pso_id INT NOT NULL,
    officer_id INT,
    submission_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    estimated_completion_date DATE,
    remarks TEXT,
    priority_score INT DEFAULT 0,
    FOREIGN KEY (applicant_id) REFERENCES applicant(applicant_id) ON DELETE CASCADE,
    FOREIGN KEY (pso_id) REFERENCES pso(pso_id) ON DELETE CASCADE,
    FOREIGN KEY (officer_id) REFERENCES officer(officer_id) ON DELETE SET NULL
);

-- Document Verification Table
CREATE TABLE document_verification (
    verification_id SERIAL PRIMARY KEY,
    application_id INT NOT NULL,
    document_type VARCHAR(50) NOT NULL, -- 'Birth Certificate', 'ID Proof', 'Address Proof', etc.
    document_status document_status DEFAULT 'Pending',
    verified_by INT,
    verification_date TIMESTAMP,
    remarks TEXT,
    FOREIGN KEY (application_id) REFERENCES application(application_id) ON DELETE CASCADE,
    FOREIGN KEY (verified_by) REFERENCES officer(officer_id) ON DELETE SET NULL
);

-- Passport Table
CREATE TABLE passport (
    passport_id SERIAL PRIMARY KEY,
    application_id INT NOT NULL UNIQUE,
    applicant_id INT NOT NULL,
    passport_number VARCHAR(20) UNIQUE,
    issue_date TIMESTAMP,
    expiry_date DATE,
    issued_by INT,
    status VARCHAR(20) DEFAULT 'Active',
    FOREIGN KEY (application_id) REFERENCES application(application_id) ON DELETE CASCADE,
    FOREIGN KEY (applicant_id) REFERENCES applicant(applicant_id) ON DELETE CASCADE,
    FOREIGN KEY (issued_by) REFERENCES officer(officer_id) ON DELETE SET NULL
);

-- Create indexes for better query performance
CREATE INDEX idx_applicant_email ON applicant(email);
CREATE INDEX idx_applicant_aadhar ON applicant(aadhar_number);
CREATE INDEX idx_application_status ON application(application_status);
CREATE INDEX idx_application_pso ON application(pso_id);
CREATE INDEX idx_application_officer ON application(officer_id);
CREATE INDEX idx_document_verification_status ON document_verification(document_status);
CREATE INDEX idx_passport_number ON passport(passport_number);
