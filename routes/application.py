from flask import Blueprint, request, jsonify
from models import db, Application, Officer, Applicant, DocumentVerification, Passport
from datetime import datetime, timedelta
from sqlalchemy import func

application_bp = Blueprint('application', __name__, url_prefix='/api/application')

def calculate_priority_score(passport_type):
    """Calculate priority score based on passport type"""
    priority_map = {
        'Tatkal': 10,
        'Renewal': 5,
        'Fresh': 1
    }
    return priority_map.get(passport_type, 1)

def assign_officer(pso_id):
    """Automatically assign officer with least workload"""
    officers = Officer.query.filter(
        Officer.pso_id == pso_id,
        Officer.current_workload < Officer.max_capacity
    ).order_by(Officer.current_workload).first()
    
    return officers

@application_bp.route('/submit', methods=['POST'])
def submit_application():
    """Submit a new passport application"""
    data = request.json
    
    try:
        # Calculate priority
        priority_score = calculate_priority_score(data.get('passport_type'))
        
        # Create application
        application = Application(
            applicant_id=data.get('applicant_id'),
            passport_type=data.get('passport_type'),
            pso_id=data.get('pso_id'),
            application_status='Submitted',
            priority_score=priority_score,
            remarks=data.get('remarks', '')
        )
        
        db.session.add(application)
        db.session.flush()
        
        # Auto-assign officer based on workload
        officer = assign_officer(data.get('pso_id'))
        if officer:
            application.officer_id = officer.officer_id
            officer.current_workload += 1
        
        # Calculate estimated completion date based on priority
        days_to_complete = {
            'Tatkal': 1,
            'Renewal': 5,
            'Fresh': 10
        }
        days = days_to_complete.get(data.get('passport_type'), 10)
        application.estimated_completion_date = datetime.now().date() + timedelta(days=days)
        
        # Create default document verification entries
        document_types = ['Birth Certificate', 'ID Proof', 'Address Proof', 'Photograph']
        for doc_type in document_types:
            doc_verification = DocumentVerification(
                application_id=application.application_id,
                document_type=doc_type,
                document_status='Pending'
            )
            db.session.add(doc_verification)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Application submitted successfully',
            'application_id': application.application_id,
            'estimated_completion': str(application.estimated_completion_date),
            'assigned_officer': officer.officer_name if officer else None
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400

@application_bp.route('/<int:application_id>', methods=['GET'])
def get_application(application_id):
    """Get application details"""
    application = Application.query.get_or_404(application_id)
    
    applicant = Applicant.query.get(application.applicant_id)
    documents = [
        {
            'verification_id': doc.verification_id,
            'document_type': doc.document_type,
            'document_status': doc.document_status,
            'verification_date': str(doc.verification_date) if doc.verification_date else None,
            'remarks': doc.remarks
        } for doc in application.documents
    ]
    
    return jsonify({
        'application_id': application.application_id,
        'applicant_name': f"{applicant.first_name} {applicant.last_name}",
        'passport_type': application.passport_type,
        'application_status': application.application_status,
        'submission_date': str(application.submission_date),
        'estimated_completion_date': str(application.estimated_completion_date),
        'pso_id': application.pso_id,
        'officer_id': application.officer_id,
        'priority_score': application.priority_score,
        'documents': documents,
        'remarks': application.remarks
    }), 200

@application_bp.route('/<int:application_id>/status', methods=['PUT'])
def update_application_status(application_id):
    """Update application status"""
    data = request.json
    application = Application.query.get_or_404(application_id)
    
    try:
        old_status = application.application_status
        application.application_status = data.get('status')
        
        if data.get('remarks'):
            application.remarks = data.get('remarks')
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Status updated from {old_status} to {data.get("status")}',
            'application_id': application_id
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400

@application_bp.route('/list/all', methods=['GET'])
def list_applications():
    """List all applications with filtering"""
    status = request.args.get('status')
    pso_id = request.args.get('pso_id', type=int)
    passport_type = request.args.get('passport_type')
    
    query = Application.query
    
    if status:
        query = query.filter_by(application_status=status)
    if pso_id:
        query = query.filter_by(pso_id=pso_id)
    if passport_type:
        query = query.filter_by(passport_type=passport_type)
    
    applications = query.all()
    
    return jsonify({
        'count': len(applications),
        'applications': [
            {
                'application_id': app.application_id,
                'applicant_id': app.applicant_id,
                'passport_type': app.passport_type,
                'application_status': app.application_status,
                'submission_date': str(app.submission_date),
                'priority_score': app.priority_score,
                'officer_id': app.officer_id
            } for app in applications
        ]
    }), 200

@application_bp.route('/analytics/distribution', methods=['GET'])
def analytics_distribution():
    """Get application distribution across PSOs"""
    pso_id = request.args.get('pso_id', type=int)
    
    query = db.session.query(
        Application.pso_id,
        Application.application_status,
        func.count(Application.application_id).label('count')
    ).group_by(Application.pso_id, Application.application_status)
    
    if pso_id:
        query = query.filter(Application.pso_id == pso_id)
    
    results = query.all()
    
    distribution = {}
    for pso_id_val, status, count in results:
        if pso_id_val not in distribution:
            distribution[pso_id_val] = {}
        distribution[pso_id_val][status] = count
    
    return jsonify({
        'distribution': distribution
    }), 200

@application_bp.route('/analytics/workload', methods=['GET'])
def analytics_workload():
    """Get officer workload distribution"""
    officers = Officer.query.all()
    
    workload_data = [
        {
            'officer_id': officer.officer_id,
            'officer_name': officer.officer_name,
            'pso_id': officer.pso_id,
            'current_workload': officer.current_workload,
            'max_capacity': officer.max_capacity,
            'utilization_percentage': (officer.current_workload / officer.max_capacity * 100) if officer.max_capacity > 0 else 0
        } for officer in officers
    ]
    
    return jsonify({
        'count': len(workload_data),
        'workload_data': workload_data
    }), 200
