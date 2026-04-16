from flask import Blueprint, request, jsonify, render_template
from models import db, Applicant, Address, Application, Officer, PSO, DocumentVerification, Passport
from datetime import datetime, timedelta
from sqlalchemy import func

applicant_bp = Blueprint('applicant', __name__, url_prefix='/api/applicant')

@applicant_bp.route('/register', methods=['POST'])
def register():
    """Register a new applicant"""
    data = request.json
    
    try:
        applicant = Applicant(
            first_name=data.get('first_name'),
            last_name=data.get('last_name'),
            date_of_birth=datetime.strptime(data.get('date_of_birth'), '%Y-%m-%d').date(),
            gender=data.get('gender'),
            email=data.get('email'),
            phone=data.get('phone'),
            aadhar_number=data.get('aadhar_number')
        )
        db.session.add(applicant)
        db.session.flush()
        
        # Add addresses
        if data.get('addresses'):
            for addr in data.get('addresses'):
                address = Address(
                    applicant_id=applicant.applicant_id,
                    address_type=addr.get('address_type'),
                    street_address=addr.get('street_address'),
                    city=addr.get('city'),
                    state=addr.get('state'),
                    postal_code=addr.get('postal_code'),
                    country=addr.get('country', 'India')
                )
                db.session.add(address)
        
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Applicant registered successfully',
            'applicant_id': applicant.applicant_id
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400

@applicant_bp.route('/<int:applicant_id>', methods=['GET'])
def get_applicant(applicant_id):
    """Get applicant details"""
    applicant = Applicant.query.get_or_404(applicant_id)
    
    addresses = [
        {
            'address_id': addr.address_id,
            'address_type': addr.address_type,
            'street_address': addr.street_address,
            'city': addr.city,
            'state': addr.state,
            'postal_code': addr.postal_code,
            'country': addr.country
        } for addr in applicant.addresses
    ]
    
    return jsonify({
        'applicant_id': applicant.applicant_id,
        'first_name': applicant.first_name,
        'last_name': applicant.last_name,
        'date_of_birth': str(applicant.date_of_birth),
        'gender': applicant.gender,
        'email': applicant.email,
        'phone': applicant.phone,
        'aadhar_number': applicant.aadhar_number,
        'addresses': addresses
    }), 200

@applicant_bp.route('/search', methods=['GET'])
def search_applicants():
    """Search applicants by email or aadhar"""
    email = request.args.get('email')
    aadhar = request.args.get('aadhar')
    
    query = Applicant.query
    if email:
        query = query.filter_by(email=email)
    if aadhar:
        query = query.filter_by(aadhar_number=aadhar)
    
    applicants = query.all()
    return jsonify({
        'count': len(applicants),
        'applicants': [
            {
                'applicant_id': a.applicant_id,
                'first_name': a.first_name,
                'last_name': a.last_name,
                'email': a.email,
                'phone': a.phone
            } for a in applicants
        ]
    }), 200
