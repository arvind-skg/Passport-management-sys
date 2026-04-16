from flask import Blueprint, request, jsonify
from models import db, DocumentVerification, Officer, Application
from datetime import datetime

verification_bp = Blueprint('verification', __name__, url_prefix='/api/verification')

@verification_bp.route('/verify', methods=['POST'])
def verify_document():
    """Verify a document"""
    data = request.json
    
    try:
        verification = DocumentVerification.query.get_or_404(data.get('verification_id'))
        
        verification.document_status = data.get('status')
        verification.verified_by = data.get('officer_id')
        verification.verification_date = datetime.utcnow()
        verification.remarks = data.get('remarks', '')
        
        db.session.commit()
        
        # Check if all documents are verified
        application = verification.application
        all_verified = all(doc.document_status == 'Approved' for doc in application.documents)
        
        if all_verified:
            application.application_status = 'Verified'
            db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Document verified as {data.get("status")}',
            'all_documents_verified': all_verified
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400

@verification_bp.route('/documents/<int:application_id>', methods=['GET'])
def get_documents(application_id):
    """Get all documents for an application"""
    documents = DocumentVerification.query.filter_by(application_id=application_id).all()
    
    docs_list = [
        {
            'verification_id': doc.verification_id,
            'document_type': doc.document_type,
            'document_status': doc.document_status,
            'verified_by': doc.verified_by,
            'verification_date': str(doc.verification_date) if doc.verification_date else None,
            'remarks': doc.remarks
        } for doc in documents
    ]
    
    return jsonify({
        'application_id': application_id,
        'total_documents': len(docs_list),
        'verified_count': len([d for d in docs_list if d['document_status'] == 'Approved']),
        'documents': docs_list
    }), 200

@verification_bp.route('/status/<int:application_id>', methods=['GET'])
def get_verification_status(application_id):
    """Get overall verification status for an application"""
    documents = DocumentVerification.query.filter_by(application_id=application_id).all()
    
    total = len(documents)
    approved = len([d for d in documents if d.document_status == 'Approved'])
    rejected = len([d for d in documents if d.document_status == 'Rejected'])
    pending = len([d for d in documents if d.document_status == 'Pending'])
    
    overall_status = 'Pending'
    if rejected > 0:
        overall_status = 'Rejected'
    elif approved == total:
        overall_status = 'Approved'
    elif approved > 0:
        overall_status = 'Partially Approved'
    
    return jsonify({
        'application_id': application_id,
        'overall_status': overall_status,
        'total_documents': total,
        'approved': approved,
        'rejected': rejected,
        'pending': pending,
        'completion_percentage': (approved / total * 100) if total > 0 else 0
    }), 200
