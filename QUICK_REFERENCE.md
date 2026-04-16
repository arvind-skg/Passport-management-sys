# Quick Reference Guide

## File Structure

```
d:\dbms/
├── app.py                      # Main Flask application
├── config.py                   # Configuration management
├── models.py                   # SQLAlchemy ORM models
├── requirements.txt            # Python dependencies
├── .env.example                # Environment template
├── README.md                   # Project overview
├── SETUP_GUIDE.md              # Installation instructions
├── ARCHITECTURE.md             # System design
├── QUICK_REFERENCE.md          # This file
│
├── database/
│   ├── schema.sql              # Database structure
│   └── seed_data.sql           # Sample data
│
├── routes/
│   ├── __init__.py
│   ├── applicant.py            # Applicant management APIs
│   ├── application.py          # Application workflow APIs
│   ├── verification.py         # Document verification APIs
│   ├── passport.py             # Passport generation APIs
│   ├── officer.py              # Officer management APIs
│   └── pso.py                  # PSO management APIs
│
├── templates/
│   ├── base.html               # Base layout template
│   ├── index.html              # Home page
│   ├── register.html           # Applicant registration
│   ├── application.html        # Application submission
│   ├── search.html             # Search interface
│   └── dashboard.html          # Analytics dashboard
│
└── static/
    ├── css/
    │   └── style.css           # Styling
    └── js/
        └── script.js           # JavaScript utilities
```

---

## Starting the Application

### 1. First Time Setup
```bash
cd d:\dbms
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Create Database
```bash
psql -U postgres
CREATE DATABASE passport_db;
\q

psql -U postgres -d passport_db -f database/schema.sql
psql -U postgres -d passport_db -f database/seed_data.sql
```

### 3. Configure Environment
```bash
cp .env.example .env
# Edit .env and update DATABASE_URL if needed
```

### 4. Run Application
```bash
python app.py
# Application starts at http://localhost:5000
```

---

## Common API Calls

### Applicant Registration
```bash
curl -X POST http://localhost:5000/api/applicant/register \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe",
    "date_of_birth": "1990-05-15",
    "gender": "Male",
    "email": "john@example.com",
    "phone": "9876543210",
    "aadhar_number": "123456789012",
    "addresses": [{
      "address_type": "Permanent",
      "street_address": "123 Main St",
      "city": "Delhi",
      "state": "Delhi",
      "postal_code": "110001"
    }]
  }'
```

### Submit Application
```bash
curl -X POST http://localhost:5000/api/application/submit \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": 1,
    "pso_id": 1,
    "passport_type": "Fresh",
    "remarks": "New passport application"
  }'
```

### Check Application Status
```bash
curl http://localhost:5000/api/application/1
```

### Verify Document
```bash
curl -X POST http://localhost:5000/api/verification/verify \
  -H "Content-Type: application/json" \
  -d '{
    "verification_id": 1,
    "status": "Approved",
    "officer_id": 1,
    "remarks": "Document verified"
  }'
```

### Issue Passport
```bash
curl -X POST http://localhost:5000/api/passport/issue \
  -H "Content-Type: application/json" \
  -d '{
    "application_id": 1,
    "officer_id": 1
  }'
```

### View Officer Workload
```bash
curl http://localhost:5000/api/application/analytics/workload
```

### Get PSO Dashboard
```bash
curl http://localhost:5000/api/pso/1/dashboard
```

---

## Web Pages

| URL | Purpose |
|-----|---------|
| `/` | Home page |
| `/dashboard` | Analytics dashboard |
| `/applicant/register` | Registration form |
| `/application/submit` | Application form |
| `/search` | Search interface |

---

## Database Queries

### List All Applicants
```sql
SELECT applicant_id, first_name, last_name, email, phone 
FROM applicant;
```

### Applications by Status
```sql
SELECT application_id, applicant_id, passport_type, application_status 
FROM application 
WHERE application_status = 'Submitted';
```

### Officer Workload
```sql
SELECT officer_name, current_workload, max_capacity, 
       ROUND(current_workload * 100 / max_capacity, 2) as utilization
FROM officer;
```

### Pending Documents
```sql
SELECT av.verification_id, av.application_id, av.document_type 
FROM document_verification av
WHERE av.document_status = 'Pending';
```

### Active Passports
```sql
SELECT p.passport_number, a.first_name, a.last_name, p.expiry_date
FROM passport p
JOIN applicant a ON p.applicant_id = a.applicant_id
WHERE p.status = 'Active';
```

### PSO Application Count
```sql
SELECT pso.pso_name, COUNT(*) as app_count
FROM application a
JOIN pso ON a.pso_id = pso.pso_id
GROUP BY pso.pso_name;
```

---

## Troubleshooting

### Problem: Port 5000 in use
**Solution**: Change port in `app.py` or stop other process
```bash
# Find process using port 5000
netstat -ano | findstr :5000
# Kill process (Windows)
taskkill /PID <PID> /F
```

### Problem: Database connection error
**Solution**: 
1. Verify PostgreSQL running: `psql -U postgres`
2. Check DATABASE_URL in .env
3. Ensure database exists: `psql -l`

### Problem: Module import error
**Solution**: Activate virtual environment
```bash
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
```

### Problem: CSS/JS not loading
**Solution**: Clear browser cache (Ctrl+Shift+Delete)

---

## Database Maintenance

### Backup
```bash
pg_dump -U postgres passport_db > backup.sql
```

### Restore
```bash
createdb -U postgres passport_db
psql -U postgres passport_db < backup.sql
```

### Reset (DELETE ALL DATA)
```bash
dropdb -U postgres passport_db
createdb -U postgres passport_db
psql -U postgres -d passport_db -f database/schema.sql
```

---

## Key Features Summary

| Feature | Implementation |
|---------|-----------------|
| Applicant Reg | `/api/applicant/register` |
| App Submit | `/api/application/submit` |
| Auto Officer Assign | Workload-based balancing |
| Priority Levels | Tatkal (10), Renewal (5), Fresh (1) |
| Doc Verification | `/api/verification/verify` |
| Passport Issue | `/api/passport/issue` |
| Analytics | `/api/application/analytics/*` |
| Dashboard | `/dashboard` |

---

## Performance Tips

1. **Database Indexes**: Already created for common queries
2. **Connection Pooling**: Configured in SQLAlchemy
3. **API Caching**: Use HTTP caching headers
4. **Query Optimization**: Use joins efficiently
5. **Pagination**: Implement for large result sets

---

## Testing Checklist

- [ ] Register new applicant
- [ ] Submit Fresh, Renewal, Tatkal applications
- [ ] Verify documents
- [ ] Update application status
- [ ] Issue passport
- [ ] Search by email/aadhar
- [ ] View dashboard analytics
- [ ] Check officer workload
- [ ] Test PSO dashboard
- [ ] Verify error handling

---

## Environment Variables

```
DATABASE_URL=postgresql://user:password@localhost/passport_db
SECRET_KEY=your-secret-key
FLASK_ENV=development
FLASK_APP=app.py
```

---

## Default Users (from seed data)

| Type | Name | PSO | Capacity |
|------|------|-----|----------|
| Officer | Rajesh Kumar | Delhi | 50 |
| Officer | Priya Singh | Delhi | 50 |
| Officer | Amit Patel | Mumbai | 50 |
| Officer | Neha Sharma | Mumbai | 50 |

---

## Version Info

- **Python**: 3.8+
- **Flask**: 2.3.0
- **PostgreSQL**: 12+
- **SQLAlchemy**: 3.0.5

---

**Last Updated**: April 16, 2026  
**Status**: Ready for Production
