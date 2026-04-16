-- Seed Data for Passport Management System

-- Insert PSOs
INSERT INTO pso (pso_name, pso_location, pso_address, contact_phone, contact_email) VALUES
('Delhi PSO', 'New Delhi', '123 Sansad Marg, New Delhi, India', '011-1234-5678', 'delhi@pso.gov.in'),
('Mumbai PSO', 'Mumbai', '456 Marine Drive, Mumbai, India', '022-9876-5432', 'mumbai@pso.gov.in'),
('Bangalore PSO', 'Bangalore', '789 MG Road, Bangalore, India', '080-5555-0000', 'bangalore@pso.gov.in'),
('Chennai PSO', 'Chennai', '321 Mount Road, Chennai, India', '044-2233-0000', 'chennai@pso.gov.in');

-- Insert Officers
INSERT INTO officer (officer_name, designation, pso_id, current_workload, max_capacity, email) VALUES
('Rajesh Kumar', 'Senior Officer', 1, 30, 50, 'rajesh.kumar@pso.gov.in'),
('Priya Singh', 'Officer', 1, 20, 50, 'priya.singh@pso.gov.in'),
('Amit Patel', 'Senior Officer', 2, 45, 50, 'amit.patel@pso.gov.in'),
('Neha Sharma', 'Officer', 2, 25, 50, 'neha.sharma@pso.gov.in'),
('Vikram Das', 'Senior Officer', 3, 35, 50, 'vikram.das@pso.gov.in'),
('Anjali Verma', 'Officer', 3, 15, 50, 'anjali.verma@pso.gov.in'),
('Suresh Reddy', 'Officer', 4, 28, 50, 'suresh.reddy@pso.gov.in');

-- Insert Applicants
INSERT INTO applicant (first_name, last_name, date_of_birth, gender, email, phone, aadhar_number) VALUES
('John', 'Doe', '1990-05-15', 'Male', 'john.doe@example.com', '9876543210', '123456789012'),
('Jane', 'Smith', '1992-08-22', 'Female', 'jane.smith@example.com', '9876543211', '123456789013'),
('Raj', 'Kumar', '1988-03-10', 'Male', 'raj.kumar@example.com', '9876543212', '123456789014'),
('Priya', 'Singh', '1995-12-05', 'Female', 'priya.singh@example.com', '9876543213', '123456789015'),
('Amit', 'Patel', '1991-07-20', 'Male', 'amit.patel@example.com', '9876543214', '123456789016');

-- Insert Addresses
INSERT INTO address (applicant_id, address_type, street_address, city, state, postal_code, country) VALUES
(1, 'Permanent', '123 Oak Street', 'New Delhi', 'Delhi', '110001', 'India'),
(1, 'Residential', '456 Main Street', 'Gurgaon', 'Haryana', '122001', 'India'),
(2, 'Permanent', '789 Elm Street', 'Mumbai', 'Maharashtra', '400001', 'India'),
(3, 'Permanent', '321 Pine Street', 'Bangalore', 'Karnataka', '560001', 'India'),
(4, 'Permanent', '654 Cedar Street', 'Chennai', 'Tamil Nadu', '600001', 'India'),
(5, 'Permanent', '987 Maple Street', 'Pune', 'Maharashtra', '411001', 'India');

-- Insert Applications
INSERT INTO application (applicant_id, passport_type, application_status, pso_id, officer_id, estimated_completion_date, priority_score) VALUES
(1, 'Fresh', 'Submitted', 1, 1, '2026-05-16', 1),
(2, 'Renewal', 'Under Verification', 2, 3, '2026-05-15', 3),
(3, 'Tatkal', 'Verified', 3, 5, '2026-04-20', 10),
(4, 'Fresh', 'Processing', 1, 2, '2026-05-18', 2),
(5, 'Renewal', 'Ready for Issuance', 4, 7, '2026-04-18', 8);

-- Insert Document Verifications
INSERT INTO document_verification (application_id, document_type, document_status, verified_by, verification_date, remarks) VALUES
(1, 'Birth Certificate', 'Pending', NULL, NULL, 'Awaiting verification'),
(2, 'ID Proof', 'Approved', 3, '2026-04-10', 'Aadhaar verified'),
(2, 'Address Proof', 'Approved', 3, '2026-04-10', 'Utility bill verified'),
(3, 'Birth Certificate', 'Approved', 5, '2026-04-12', 'Document verified'),
(3, 'ID Proof', 'Approved', 5, '2026-04-12', 'PAN verified'),
(4, 'Birth Certificate', 'Pending', NULL, NULL, 'Under review'),
(5, 'ID Proof', 'Approved', 7, '2026-04-08', 'Voter ID verified'),
(5, 'Address Proof', 'Approved', 7, '2026-04-08', 'Electricity bill verified');

-- Insert Passports (for completed applications)
INSERT INTO passport (application_id, applicant_id, passport_number, issue_date, expiry_date, issued_by, status) VALUES
(5, 5, 'L87654321', '2026-04-15', '2036-04-15', 7, 'Active');
