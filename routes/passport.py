from flask import Blueprint, request, jsonify
from models import db, Passport, Application, Applicant, Officer
from datetime import datetime, timedelta
import string
import random

passport_bp = Blueprint('passport', __name__, url_prefix='/api/passport')

def generate_passport_number():
    """Generate a unique passport number"""
    # Format: Letter + 8 digits
    letter = random.choice(string.ascii_uppercase)
    number = ''.join(random.choices(string.digits, k=8))
    passport_number = letter + number
    
    # Check if unique
    while Passport.query.filter_by(passport_number=passport_number).first():
        letter = random.choice(string.ascii_uppercase)
        number = ''.join(random.choices(string.digits, k=8))
        passport_number = letter + number
    
    return passport_number

@passport_bp.route('/issue', methods=['POST'])
def issue_passport():
    """Issue a passport after application is ready"""
    data = request.json
    
    try:
        application = Application.query.get_or_404(data.get('application_id'))
        
        # Check if application status is "Ready for Issuance"
        if application.application_status != 'Ready for Issuance':
            return jsonify({
                'success': False,
                'error': 'Application is not ready for issuance'
            }), 400
        
        # Check if passport already exists
        existing_passport = Passport.query.filter_by(application_id=application.application_id).first()
        if existing_passport:
            return jsonify({
                'success': False,
                'error': 'Passport already issued for this application'
            }), 400
        
        # Create passport
        passport_number = generate_passport_number()
        issue_date = datetime.utcnow()
        expiry_date = issue_date + timedelta(days=365*10)  # 10-year validity
        
        passport = Passport(
            application_id=application.application_id,
            applicant_id=application.applicant_id,
            passport_number=passport_number,
            issue_date=issue_date,
            expiry_date=expiry_date.date(),
            issued_by=data.get('officer_id'),
            status='Active'
        )
        
        db.session.add(passport)
        
        # Update application status
        application.application_status = 'Passport Issued'
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Passport issued successfully',
            'passport_id': passport.passport_id,
            'passport_number': passport_number,
            'issue_date': str(issue_date),
            'expiry_date': str(expiry_date.date())
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400

@passport_bp.route('/<int:passport_id>', methods=['GET'])
def get_passport(passport_id):
    """Get passport details"""
    passport = Passport.query.get_or_404(passport_id)
    applicant = Applicant.query.get(passport.applicant_id)
    officer = Officer.query.get(passport.issued_by) if passport.issued_by else None
    
    return jsonify({
        'passport_id': passport.passport_id,
        'passport_number': passport.passport_number,
        'applicant_name': f"{applicant.first_name} {applicant.last_name}",
        'applicant_dob': str(applicant.date_of_birth),
        'issue_date': str(passport.issue_date),
        'expiry_date': str(passport.expiry_date),
        'issued_by': officer.officer_name if officer else None,
        'status': passport.status
    }), 200

@passport_bp.route('/search', methods=['GET'])
def search_passport():
    """Search passport by number or applicant"""
    passport_number = request.args.get('passport_number')
    applicant_id = request.args.get('applicant_id', type=int)
    
    query = Passport.query
    
    if passport_number:
        query = query.filter_by(passport_number=passport_number)
    if applicant_id:
        query = query.filter_by(applicant_id=applicant_id)
    
    passports = query.all()
    
    return jsonify({
        'count': len(passports),
        'passports': [
            {
                'passport_id': p.passport_id,
                'passport_number': p.passport_number,
                'applicant_id': p.applicant_id,
                'issue_date': str(p.issue_date),
                'expiry_date': str(p.expiry_date),
                'status': p.status
            } for p in passports
        ]
    }), 200

@passport_bp.route('/<int:passport_id>/renew', methods=['POST'])
def renew_passport(passport_id):
    """Mark passport as renewed"""
    data = request.json
    
    try:
        passport = Passport.query.get_or_404(passport_id)
        
        # Create new passport with updated expiry
        new_issue_date = datetime.utcnow()
        new_expiry_date = new_issue_date + timedelta(days=365*10)
        
        passport.issue_date = new_issue_date
        passport.expiry_date = new_expiry_date.date()
        passport.issued_by = data.get('officer_id')
        passport.status = 'Active'
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Passport renewed successfully',
            'new_expiry_date': str(new_expiry_date.date())
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400
