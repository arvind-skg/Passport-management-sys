from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
from sqlalchemy import func

db = SQLAlchemy()

class PSO(db.Model):
    """Passport Seva Office model"""
    __tablename__ = 'pso'
    
    pso_id = db.Column(db.Integer, primary_key=True)
    pso_name = db.Column(db.String(100), nullable=False)
    pso_location = db.Column(db.String(100), nullable=False)
    pso_address = db.Column(db.Text, nullable=False)
    contact_phone = db.Column(db.String(15))
    contact_email = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    officers = db.relationship('Officer', backref='pso', lazy=True, cascade='all, delete-orphan')
    applications = db.relationship('Application', backref='pso', lazy=True)

class Officer(db.Model):
    """Officer model"""
    __tablename__ = 'officer'
    
    officer_id = db.Column(db.Integer, primary_key=True)
    officer_name = db.Column(db.String(100), nullable=False)
    designation = db.Column(db.String(50), nullable=False)
    pso_id = db.Column(db.Integer, db.ForeignKey('pso.pso_id'), nullable=False)
    current_workload = db.Column(db.Integer, default=0)
    max_capacity = db.Column(db.Integer, default=50)
    email = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    applications = db.relationship('Application', backref='assigned_officer', lazy=True)
    verifications = db.relationship('DocumentVerification', backref='verified_by_officer', lazy=True)
    passports = db.relationship('Passport', backref='issued_by_officer', lazy=True)

class Applicant(db.Model):
    """Applicant model"""
    __tablename__ = 'applicant'
    
    applicant_id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    gender = db.Column(db.String(10))
    email = db.Column(db.String(100), unique=True)
    phone = db.Column(db.String(15))
    aadhar_number = db.Column(db.String(12), unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    addresses = db.relationship('Address', backref='applicant', lazy=True, cascade='all, delete-orphan')
    applications = db.relationship('Application', backref='applicant', lazy=True, cascade='all, delete-orphan')
    passports = db.relationship('Passport', backref='applicant_ref', lazy=True)

class Address(db.Model):
    """Address model"""
    __tablename__ = 'address'
    
    address_id = db.Column(db.Integer, primary_key=True)
    applicant_id = db.Column(db.Integer, db.ForeignKey('applicant.applicant_id'), nullable=False)
    address_type = db.Column(db.String(20))
    street_address = db.Column(db.Text, nullable=False)
    city = db.Column(db.String(50), nullable=False)
    state = db.Column(db.String(50), nullable=False)
    postal_code = db.Column(db.String(10))
    country = db.Column(db.String(50), default='India')

class Application(db.Model):
    """Application model"""
    __tablename__ = 'application'
    
    application_id = db.Column(db.Integer, primary_key=True)
    applicant_id = db.Column(db.Integer, db.ForeignKey('applicant.applicant_id'), nullable=False)
    passport_type = db.Column(db.String(20), nullable=False)  # Fresh, Renewal, Tatkal
    application_status = db.Column(db.String(50), default='Submitted')
    pso_id = db.Column(db.Integer, db.ForeignKey('pso.pso_id'), nullable=False)
    officer_id = db.Column(db.Integer, db.ForeignKey('officer.officer_id'), nullable=True)
    submission_date = db.Column(db.DateTime, default=datetime.utcnow)
    estimated_completion_date = db.Column(db.Date)
    remarks = db.Column(db.Text)
    priority_score = db.Column(db.Integer, default=0)
    
    documents = db.relationship('DocumentVerification', backref='application', lazy=True, cascade='all, delete-orphan')
    passport = db.relationship('Passport', backref='application_ref', uselist=False, cascade='all, delete-orphan')

class DocumentVerification(db.Model):
    """Document Verification model"""
    __tablename__ = 'document_verification'
    
    verification_id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey('application.application_id'), nullable=False)
    document_type = db.Column(db.String(50), nullable=False)
    document_status = db.Column(db.String(20), default='Pending')
    verified_by = db.Column(db.Integer, db.ForeignKey('officer.officer_id'), nullable=True)
    verification_date = db.Column(db.DateTime)
    remarks = db.Column(db.Text)

class Passport(db.Model):
    """Passport model"""
    __tablename__ = 'passport'
    
    passport_id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey('application.application_id'), nullable=False, unique=True)
    applicant_id = db.Column(db.Integer, db.ForeignKey('applicant.applicant_id'), nullable=False)
    passport_number = db.Column(db.String(20), unique=True)
    issue_date = db.Column(db.DateTime)
    expiry_date = db.Column(db.Date)
    issued_by = db.Column(db.Integer, db.ForeignKey('officer.officer_id'), nullable=True)
    status = db.Column(db.String(20), default='Active')
