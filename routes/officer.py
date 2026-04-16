from flask import Blueprint, request, jsonify
from models import db, Officer, PSO
from sqlalchemy import func

officer_bp = Blueprint('officer', __name__, url_prefix='/api/officer')

@officer_bp.route('/list', methods=['GET'])
def list_officers():
    """List all officers"""
    pso_id = request.args.get('pso_id', type=int)
    
    query = Officer.query
    
    if pso_id:
        query = query.filter_by(pso_id=pso_id)
    
    officers = query.all()
    
    return jsonify({
        'count': len(officers),
        'officers': [
            {
                'officer_id': o.officer_id,
                'officer_name': o.officer_name,
                'designation': o.designation,
                'pso_id': o.pso_id,
                'current_workload': o.current_workload,
                'max_capacity': o.max_capacity,
                'email': o.email,
                'utilization': (o.current_workload / o.max_capacity * 100) if o.max_capacity > 0 else 0
            } for o in officers
        ]
    }), 200

@officer_bp.route('/<int:officer_id>', methods=['GET'])
def get_officer(officer_id):
    """Get officer details"""
    officer = Officer.query.get_or_404(officer_id)
    pso = PSO.query.get(officer.pso_id)
    
    return jsonify({
        'officer_id': officer.officer_id,
        'officer_name': officer.officer_name,
        'designation': officer.designation,
        'pso_id': officer.pso_id,
        'pso_name': pso.pso_name if pso else None,
        'current_workload': officer.current_workload,
        'max_capacity': officer.max_capacity,
        'email': officer.email,
        'utilization_percentage': (officer.current_workload / officer.max_capacity * 100) if officer.max_capacity > 0 else 0,
        'applications_count': len(officer.applications),
        'verifications_count': len(officer.verifications),
        'passports_issued_count': len(officer.passports)
    }), 200

@officer_bp.route('/pso/<int:pso_id>/available', methods=['GET'])
def get_available_officers(pso_id):
    """Get available officers in a PSO"""
    officers = Officer.query.filter(
        Officer.pso_id == pso_id,
        Officer.current_workload < Officer.max_capacity
    ).order_by(Officer.current_workload).all()
    
    return jsonify({
        'count': len(officers),
        'officers': [
            {
                'officer_id': o.officer_id,
                'officer_name': o.officer_name,
                'current_workload': o.current_workload,
                'max_capacity': o.max_capacity,
                'available_slots': o.max_capacity - o.current_workload
            } for o in officers
        ]
    }), 200

@officer_bp.route('/<int:officer_id>/workload', methods=['PUT'])
def update_workload(officer_id):
    """Update officer workload"""
    data = request.json
    
    try:
        officer = Officer.query.get_or_404(officer_id)
        officer.current_workload = data.get('current_workload', officer.current_workload)
        officer.max_capacity = data.get('max_capacity', officer.max_capacity)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Workload updated successfully',
            'current_workload': officer.current_workload,
            'max_capacity': officer.max_capacity
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400
