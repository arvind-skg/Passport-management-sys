from flask import Blueprint, request, jsonify
from models import db, PSO, Officer, Application
from sqlalchemy import func

pso_bp = Blueprint('pso', __name__, url_prefix='/api/pso')

@pso_bp.route('/list', methods=['GET'])
def list_psos():
    """List all PSOs"""
    psos = PSO.query.all()
    
    return jsonify({
        'count': len(psos),
        'psos': [
            {
                'pso_id': p.pso_id,
                'pso_name': p.pso_name,
                'pso_location': p.pso_location,
                'pso_address': p.pso_address,
                'contact_phone': p.contact_phone,
                'contact_email': p.contact_email,
                'officers_count': len(p.officers),
                'applications_count': len(p.applications)
            } for p in psos
        ]
    }), 200

@pso_bp.route('/<int:pso_id>', methods=['GET'])
def get_pso(pso_id):
    """Get PSO details"""
    pso = PSO.query.get_or_404(pso_id)
    
    officers = [
        {
            'officer_id': o.officer_id,
            'officer_name': o.officer_name,
            'designation': o.designation,
            'current_workload': o.current_workload,
            'max_capacity': o.max_capacity
        } for o in pso.officers
    ]
    
    # Get application stats
    applications = Application.query.filter_by(pso_id=pso_id).all()
    status_count = {}
    for app in applications:
        status_count[app.application_status] = status_count.get(app.application_status, 0) + 1
    
    return jsonify({
        'pso_id': pso.pso_id,
        'pso_name': pso.pso_name,
        'pso_location': pso.pso_location,
        'pso_address': pso.pso_address,
        'contact_phone': pso.contact_phone,
        'contact_email': pso.contact_email,
        'officers': officers,
        'total_officers': len(pso.officers),
        'total_applications': len(applications),
        'application_status_distribution': status_count
    }), 200

@pso_bp.route('/<int:pso_id>/dashboard', methods=['GET'])
def pso_dashboard(pso_id):
    """Get PSO dashboard statistics"""
    pso = PSO.query.get_or_404(pso_id)
    
    # Get applications
    applications = Application.query.filter_by(pso_id=pso_id).all()
    
    # Status distribution
    status_distribution = {}
    for app in applications:
        status_distribution[app.application_status] = status_distribution.get(app.application_status, 0) + 1
    
    # Passport type distribution
    passport_type_dist = {}
    for app in applications:
        passport_type_dist[app.passport_type] = passport_type_dist.get(app.passport_type, 0) + 1
    
    # Officer workload
    total_capacity = sum(o.max_capacity for o in pso.officers)
    total_workload = sum(o.current_workload for o in pso.officers)
    
    # Average processing time
    avg_priority = sum(app.priority_score for app in applications) / len(applications) if applications else 0
    
    return jsonify({
        'pso_id': pso.pso_id,
        'pso_name': pso.pso_name,
        'total_applications': len(applications),
        'total_officers': len(pso.officers),
        'total_capacity': total_capacity,
        'total_workload': total_workload,
        'capacity_utilization': (total_workload / total_capacity * 100) if total_capacity > 0 else 0,
        'average_priority_score': avg_priority,
        'status_distribution': status_distribution,
        'passport_type_distribution': passport_type_dist,
        'officers': [
            {
                'officer_id': o.officer_id,
                'officer_name': o.officer_name,
                'current_workload': o.current_workload,
                'max_capacity': o.max_capacity,
                'utilization': (o.current_workload / o.max_capacity * 100) if o.max_capacity > 0 else 0
            } for o in pso.officers
        ]
    }), 200
