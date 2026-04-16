# Passport Management System (PMS)

A comprehensive database-driven web application designed to efficiently manage the complete lifecycle of passport issuance.

## Features

- **Applicant Registration**: Easy registration with address management
- **Application Management**: Submit Fresh, Renewal, or Tatkal passport applications
- **Document Verification**: Automated document verification workflow
- **Intelligent Officer Assignment**: Auto-assign officers based on workload
- **Priority-Based Processing**: Tatkal, Renewal, and Fresh priority levels
- **Analytics Dashboard**: Real-time monitoring of application distribution and workload
- **Passport Generation**: Generate and manage passport numbers
- **Scalable Architecture**: Built with PostgreSQL and Flask for reliability

## System Architecture

### Database Schema
- **Applicant**: User registration and personal information
- **Address**: Permanent and residential addresses
- **Application**: Passport applications with status tracking
- **Officer**: Staff management with workload tracking
- **PSO**: Passport Seva Office locations
- **Document Verification**: Document verification workflow
- **Passport**: Issued passport records

### Technology Stack
- **Backend**: Flask (Python)
- **Database**: PostgreSQL
- **Frontend**: HTML, CSS, JavaScript
- **API**: RESTful API with CORS support

## Installation

### Prerequisites
- Python 3.8+
- PostgreSQL 12+
- pip

### Setup

1. **Clone the repository**
   ```bash
   cd d:\dbms
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   # or
   source venv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Setup PostgreSQL Database**
   ```bash
   # Create database
   createdb passport_db
   
   # Load schema
   psql -U postgres -d passport_db -f database/schema.sql
   
   # Load seed data (optional)
   psql -U postgres -d passport_db -f database/seed_data.sql
   ```

5. **Configure environment**
   ```bash
   # Copy .env.example to .env and update values
   cp .env.example .env
   ```

6. **Run the application**
   ```bash
   python app.py
   ```

The application will be available at `http://localhost:5000`

## API Endpoints

### Applicant
- `POST /api/applicant/register` - Register new applicant
- `GET /api/applicant/<id>` - Get applicant details
- `GET /api/applicant/search` - Search applicants

### Application
- `POST /api/application/submit` - Submit new application
- `GET /api/application/<id>` - Get application details
- `PUT /api/application/<id>/status` - Update status
- `GET /api/application/list/all` - List applications
- `GET /api/application/analytics/distribution` - Application distribution
- `GET /api/application/analytics/workload` - Officer workload

### Document Verification
- `POST /api/verification/verify` - Verify document
- `GET /api/verification/documents/<app_id>` - Get documents
- `GET /api/verification/status/<app_id>` - Get verification status

### Passport
- `POST /api/passport/issue` - Issue passport
- `GET /api/passport/<id>` - Get passport details
- `GET /api/passport/search` - Search passport
- `POST /api/passport/<id>/renew` - Renew passport

### Officer
- `GET /api/officer/list` - List officers
- `GET /api/officer/<id>` - Get officer details
- `GET /api/officer/pso/<pso_id>/available` - Available officers
- `PUT /api/officer/<id>/workload` - Update workload

### PSO
- `GET /api/pso/list` - List PSOs
- `GET /api/pso/<id>` - Get PSO details
- `GET /api/pso/<id>/dashboard` - PSO dashboard stats

## Web Interface

- **Home** (`/`) - Welcome page with feature overview
- **Dashboard** (`/dashboard`) - System analytics and statistics
- **Register** (`/applicant/register`) - New applicant registration
- **Submit Application** (`/application/submit`) - Application submission
- **Search** (`/search`) - Search applications, applicants, and passports

## Project Structure

```
d:\dbms/
├── app.py                 # Flask application factory
├── config.py              # Configuration management
├── models.py              # Database models
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variables template
│
├── database/
│   ├── schema.sql         # Database schema
│   └── seed_data.sql      # Sample data
│
├── routes/
│   ├── applicant.py       # Applicant routes
│   ├── application.py     # Application routes
│   ├── verification.py    # Verification routes
│   ├── passport.py        # Passport routes
│   ├── officer.py         # Officer routes
│   └── pso.py             # PSO routes
│
├── templates/
│   ├── base.html          # Base template
│   ├── index.html         # Home page
│   ├── register.html      # Registration form
│   ├── application.html   # Application form
│   ├── search.html        # Search interface
│   └── dashboard.html     # Dashboard
│
└── static/
    ├── css/
    │   └── style.css      # Stylesheet
    └── js/
        └── script.js      # JavaScript utilities
```

## Key Features

### Automatic Officer Assignment
Officers are automatically assigned based on:
- Current workload
- Maximum capacity
- PSO location

### Priority-Based Processing
Applications are prioritized:
- **Tatkal**: Priority Score 10 (1-day completion)
- **Renewal**: Priority Score 5 (5-day completion)
- **Fresh**: Priority Score 1 (10-day completion)

### Document Verification
Tracks verification status for:
- Birth Certificate
- ID Proof
- Address Proof
- Photograph

### Analytics
- Application distribution across PSOs
- Officer workload utilization
- Application status distribution
- Passport type analytics

## Database Normalization

The schema follows BCNF (Boyce-Codd Normal Form):
- Eliminates data redundancy
- Maintains referential integrity
- Efficient data retrieval
- Scalable design

## Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss proposed changes.

## License

This project is licensed under the MIT License.

## Support

For issues or queries, please contact the development team at support@pms.gov.in

---

**Last Updated**: April 16, 2026
**Version**: 1.0.0
