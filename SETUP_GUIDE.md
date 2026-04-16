# Setup Guide for Passport Management System

## Quick Start Guide

### Windows Setup

1. **Install PostgreSQL** (if not already installed)
   - Download from https://www.postgresql.org/download/windows/
   - During installation, remember the password you set for the `postgres` user

2. **Create Database**
   ```powershell
   # Open Command Prompt or PowerShell
   cd d:\dbms
   
   # Connect to PostgreSQL (use password when prompted)
   psql -U postgres
   
   # In psql console, create database
   CREATE DATABASE passport_db;
   \q
   ```

3. **Load Database Schema**
   ```powershell
   psql -U postgres -d passport_db -f database/schema.sql
   ```

4. **Load Sample Data (Optional)**
   ```powershell
   psql -U postgres -d passport_db -f database/seed_data.sql
   ```

5. **Setup Python Environment**
   ```powershell
   # Create virtual environment
   python -m venv venv
   
   # Activate virtual environment
   venv\Scripts\activate
   
   # Install dependencies
   pip install -r requirements.txt
   ```

6. **Configure Environment**
   ```powershell
   # Copy example environment file
   cp .env.example .env
   
   # Edit .env file and update DATABASE_URL
   # Default: postgresql://postgres:your_password@localhost/passport_db
   ```

7. **Run Application**
   ```powershell
   python app.py
   ```

The application will start at `http://localhost:5000`

---

### Linux/Mac Setup

1. **Install PostgreSQL**
   ```bash
   # Ubuntu/Debian
   sudo apt-get install postgresql postgresql-contrib
   
   # macOS
   brew install postgresql
   ```

2. **Create Database**
   ```bash
   sudo -u postgres psql
   
   # In psql console
   CREATE DATABASE passport_db;
   \q
   ```

3. **Load Schema and Data**
   ```bash
   sudo -u postgres psql -d passport_db -f database/schema.sql
   sudo -u postgres psql -d passport_db -f database/seed_data.sql
   ```

4. **Setup Python Environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

5. **Configure Environment**
   ```bash
   cp .env.example .env
   # Edit .env file with your database credentials
   ```

6. **Run Application**
   ```bash
   python app.py
   ```

---

## Troubleshooting

### Issue: Database Connection Error
**Solution:**
- Verify PostgreSQL is running
- Check DATABASE_URL in .env file
- Ensure database `passport_db` exists
- Verify username and password

### Issue: Port 5000 Already in Use
**Solution:**
```bash
# Change port in app.py or run with custom port
export FLASK_PORT=5001  # or set FLASK_PORT=5001 on Windows
python app.py
```

### Issue: Module Not Found
**Solution:**
```bash
# Ensure virtual environment is activated
# Reinstall requirements
pip install -r requirements.txt --upgrade
```

---

## Testing the System

### Test with Sample Data

1. **Access Home Page**
   - Navigate to `http://localhost:5000`

2. **Register New Applicant**
   - Go to `/applicant/register`
   - Fill the form and submit
   - Note the Applicant ID

3. **Submit Application**
   - Go to `/application/submit`
   - Enter the Applicant ID from step 2
   - Select PSO and Passport Type
   - Submit

4. **View Dashboard**
   - Go to `/dashboard`
   - Check application statistics

5. **Search Application**
   - Go to `/search`
   - Enter Application ID to track status

---

## API Testing with cURL

### Register Applicant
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
      "city": "New Delhi",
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
    "remarks": "Test application"
  }'
```

### Get Application Status
```bash
curl http://localhost:5000/api/application/1
```

### View Analytics
```bash
curl http://localhost:5000/api/application/analytics/workload
curl http://localhost:5000/api/application/analytics/distribution
```

---

## Production Deployment

### For Production Environment

1. **Update Configuration**
   - Edit `config.py` and set `DEBUG = False`
   - Use a production-grade database

2. **Use WSGI Server**
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:create_app()
   ```

3. **Setup Reverse Proxy**
   - Use Nginx or Apache as reverse proxy
   - Enable HTTPS/SSL

4. **Database Backups**
   ```bash
   pg_dump -U postgres passport_db > backup.sql
   ```

5. **Restore from Backup**
   ```bash
   psql -U postgres passport_db < backup.sql
   ```

---

## Database Maintenance

### Backup Database
```bash
pg_dump -U postgres -h localhost passport_db > passport_backup.sql
```

### Restore Database
```bash
createdb -U postgres new_passport_db
psql -U postgres new_passport_db < passport_backup.sql
```

### Reset Database
```bash
# Drop and recreate
dropdb -U postgres passport_db
createdb -U postgres passport_db
psql -U postgres -d passport_db -f database/schema.sql
```

---

## Useful Commands

### View Active Applications
```bash
psql -U postgres -d passport_db -c "SELECT * FROM application;"
```

### Check Officer Workload
```bash
psql -U postgres -d passport_db -c "SELECT officer_name, current_workload, max_capacity FROM officer;"
```

### PSO Statistics
```bash
psql -U postgres -d passport_db -c "SELECT pso_name, COUNT(*) as app_count FROM application a JOIN pso p ON a.pso_id = p.pso_id GROUP BY pso_name;"
```

---

## Support and Documentation

For detailed API documentation, see the individual route files in `/routes/`

For database schema details, see `/database/schema.sql`

For styling and frontend details, see `/static/`

---

**Version**: 1.0.0  
**Last Updated**: April 16, 2026
