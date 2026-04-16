# Architecture and Design Document

## System Overview

The Passport Management System (PMS) is a three-tier web application with the following architecture:

### Architecture Layers
1. **Presentation Layer**: Flask templates (HTML/CSS/JavaScript)
2. **Application Layer**: Flask backend with RESTful APIs
3. **Data Layer**: PostgreSQL database

## Database Design

### Entity-Relationship Diagram (Conceptual)

```
PSO
├── Officer (1:M)
│   ├── Application (1:M)
│   ├── DocumentVerification (1:M verified_by)
│   └── Passport (1:M issued_by)
│
Applicant (1:M)
├── Address (1:M)
├── Application (1:M)
└── Passport (1:M)
    └── Application (1:1)

Application (1:M)
├── DocumentVerification (1:M)
└── Passport (1:1)
```

### Table Specifications

#### PSO (Passport Seva Office)
- `pso_id` (PK): Unique identifier
- `pso_name`: Office name
- `pso_location`: Location name
- `pso_address`: Full address
- `contact_phone`: Office phone
- `contact_email`: Office email
- `created_at`: Timestamp

**Relationships**: One-to-Many with Officer and Application

---

#### Officer
- `officer_id` (PK): Unique identifier
- `officer_name`: Name
- `designation`: Job title
- `pso_id` (FK): Assigned PSO
- `current_workload`: Current cases
- `max_capacity`: Maximum capacity (default: 50)
- `email`: Contact email
- `created_at`: Timestamp

**Relationships**: 
- Many-to-One with PSO
- One-to-Many with Application
- One-to-Many with DocumentVerification
- One-to-Many with Passport

**Key Features**:
- Workload tracking for load balancing
- Automatic assignment based on capacity

---

#### Applicant
- `applicant_id` (PK): Unique identifier
- `first_name`: First name
- `last_name`: Last name
- `date_of_birth`: Date of birth
- `gender`: Gender
- `email`: Email (Unique)
- `phone`: Phone number
- `aadhar_number`: Aadhar ID (Unique)
- `created_at`: Timestamp

**Relationships**:
- One-to-Many with Address
- One-to-Many with Application
- One-to-Many with Passport

---

#### Address
- `address_id` (PK): Unique identifier
- `applicant_id` (FK): Associated applicant
- `address_type`: 'Permanent' or 'Residential'
- `street_address`: Street address
- `city`: City name
- `state`: State name
- `postal_code`: Postal code
- `country`: Country (default: 'India')

**Relationships**: Many-to-One with Applicant

**Index**: Created on applicant_id for faster lookups

---

#### Application
- `application_id` (PK): Unique identifier
- `applicant_id` (FK): Associated applicant
- `passport_type`: 'Fresh' | 'Renewal' | 'Tatkal'
- `application_status`: Current status
- `pso_id` (FK): Associated PSO
- `officer_id` (FK): Assigned officer (nullable)
- `submission_date`: Submission timestamp
- `estimated_completion_date`: Expected completion
- `remarks`: Additional notes
- `priority_score`: Priority ranking
- `created_at`: Timestamp

**Status Values**:
- Submitted
- Under Verification
- Verified
- Processing
- Ready for Issuance
- Rejected
- Passport Issued

**Priority Scores**:
- Tatkal: 10
- Renewal: 5
- Fresh: 1

**Relationships**:
- Many-to-One with Applicant
- Many-to-One with PSO
- Many-to-One with Officer
- One-to-Many with DocumentVerification
- One-to-One with Passport

**Indexes**:
- application_status (for status filtering)
- pso_id (for PSO queries)
- officer_id (for officer assignment)

---

#### DocumentVerification
- `verification_id` (PK): Unique identifier
- `application_id` (FK): Associated application
- `document_type`: Type of document
- `document_status`: 'Pending' | 'Approved' | 'Rejected'
- `verified_by` (FK): Verifying officer
- `verification_date`: Verification timestamp
- `remarks`: Verification notes

**Document Types**:
- Birth Certificate
- ID Proof (Aadhar, PAN, etc.)
- Address Proof
- Photograph

**Relationships**:
- Many-to-One with Application
- Many-to-One with Officer (verified_by)

**Index**: document_status (for filtering by status)

---

#### Passport
- `passport_id` (PK): Unique identifier
- `application_id` (FK): Source application (Unique)
- `applicant_id` (FK): Associated applicant
- `passport_number` (Unique): Passport number (e.g., L12345678)
- `issue_date`: Issue timestamp
- `expiry_date`: Expiration date
- `issued_by` (FK): Issuing officer
- `status`: 'Active' | 'Expired' | 'Cancelled'

**Relationships**:
- One-to-One with Application
- Many-to-One with Applicant
- Many-to-One with Officer

**Index**: passport_number (for search)

---

## Normalization

All tables follow **BCNF (Boyce-Codd Normal Form)**:

✓ **1NF**: All attributes contain atomic values
✓ **2NF**: All non-key attributes depend on the entire primary key
✓ **3NF**: No transitive dependencies
✓ **BCNF**: Every determinant is a candidate key

### Example: No Redundancy
- PSO information is centralized
- Officer details linked via foreign key
- No data duplication across applications

---

## Key Algorithms

### 1. Automatic Officer Assignment
```python
def assign_officer(pso_id):
    officers = Officer.query.filter(
        Officer.pso_id == pso_id,
        Officer.current_workload < Officer.max_capacity
    ).order_by(Officer.current_workload).first()
    return officers
```

**Logic**:
- Filter officers by PSO
- Filter by available capacity
- Select officer with least workload
- Update workload count

---

### 2. Priority Score Calculation
```python
def calculate_priority_score(passport_type):
    priority_map = {
        'Tatkal': 10,
        'Renewal': 5,
        'Fresh': 1
    }
    return priority_map.get(passport_type, 1)
```

**Impact**:
- Used for sorting applications
- Affects processing order
- Influences resource allocation

---

### 3. Estimated Completion Date
```python
days_to_complete = {
    'Tatkal': 1,      # 1 day
    'Renewal': 5,     # 5 days
    'Fresh': 10       # 10 days
}
completion_date = today + timedelta(days=days_to_complete[type])
```

---

### 4. Passport Number Generation
```python
def generate_passport_number():
    letter = random.choice(string.ascii_uppercase)
    number = ''.join(random.choices(string.digits, k=8))
    return letter + number  # e.g., L87654321
```

**Format**: 1 uppercase letter + 8 digits
**Uniqueness**: Checked before assignment

---

## API Workflow Examples

### Complete Application Workflow

1. **Register Applicant**
   ```
   POST /api/applicant/register
   → Creates Applicant + Addresses
   → Returns applicant_id
   ```

2. **Submit Application**
   ```
   POST /api/application/submit
   → Creates Application record
   → Auto-assigns Officer
   → Creates DocumentVerification entries
   → Returns application_id
   ```

3. **Verify Documents**
   ```
   POST /api/verification/verify
   → Updates document status
   → Checks all documents
   → Updates application status if all verified
   ```

4. **Process Application**
   ```
   PUT /api/application/<id>/status
   → Updates to "Ready for Issuance"
   ```

5. **Issue Passport**
   ```
   POST /api/passport/issue
   → Generates unique passport number
   → Creates Passport record
   → Sets 10-year expiry
   → Updates application status
   ```

---

## Performance Considerations

### Indexes Created
- `applicant_email`: Fast email lookups
- `applicant_aadhar`: Fast Aadhar searches
- `application_status`: Filter by status
- `application_pso`: PSO-specific queries
- `application_officer`: Officer workload queries
- `document_status`: Verification tracking
- `passport_number`: Passport searches

### Query Optimization
- Use foreign keys for joins
- Indexes on frequently filtered fields
- Cascading deletes to maintain referential integrity

---

## Scalability Features

1. **Workload Balancing**: Officers distributed by capacity
2. **Priority Processing**: Tatkal applications processed first
3. **Modular Architecture**: Each route is independent
4. **Database Normalization**: Minimal redundancy
5. **RESTful API**: Easy to extend and integrate

---

## Security Considerations

1. **Input Validation**: All form inputs validated
2. **SQL Injection Prevention**: Using SQLAlchemy ORM
3. **CORS Enabled**: Controlled API access
4. **Error Handling**: Generic error messages
5. **Data Integrity**: Foreign key constraints

---

## Future Enhancements

1. **Authentication**: User login and roles
2. **Payment Integration**: Online fee payment
3. **Email Notifications**: Status updates via email
4. **SMS Alerts**: WhatsApp/SMS integration
5. **Biometric Enrollment**: Fingerprint capture
6. **File Storage**: Document upload and storage
7. **Audit Trail**: Complete activity logging
8. **Advanced Analytics**: ML-based predictions

---

**Document Version**: 1.0  
**Last Updated**: April 16, 2026
