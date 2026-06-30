from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()


class Analysis(db.Model):
    """Analysis result storage"""
    __tablename__ = 'analyses'

    id = db.Column(db.String(36), primary_key=True)
    url = db.Column(db.String(2048), nullable=False, index=True)
    status = db.Column(
        db.String(20),
        default='queued',
        nullable=False,
        index=True
    )  # queued, processing, completed, failed
    progress = db.Column(db.Integer, default=0)  # 0-100
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)
    error_message = db.Column(db.Text, nullable=True)

    # Analysis results (JSON)
    seo_analysis = db.Column(db.JSON, nullable=True)
    performance_analysis = db.Column(db.JSON, nullable=True)
    technology_analysis = db.Column(db.JSON, nullable=True)
    keywords_analysis = db.Column(db.JSON, nullable=True)
    content_analysis = db.Column(db.JSON, nullable=True)
    suggestions = db.Column(db.JSON, nullable=True)

    # Metadata
    language = db.Column(db.String(5), default='en')  # en, fr, ar
    include_backlinks = db.Column(db.Boolean, default=False)
    report_generated = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {
            'id': self.id,
            'url': self.url,
            'status': self.status,
            'progress': self.progress,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'error_message': self.error_message,
            'language': self.language,
            'report_generated': self.report_generated,
            'seo': self.seo_analysis,
            'performance': self.performance_analysis,
            'technology': self.technology_analysis,
            'keywords': self.keywords_analysis,
            'content': self.content_analysis,
            'suggestions': self.suggestions,
        }

    def __repr__(self):
        return f'<Analysis {self.id}>'


class ApiKey(db.Model):
    """API keys for external services"""
    __tablename__ = 'api_keys'

    id = db.Column(db.Integer, primary_key=True)
    service = db.Column(db.String(100), unique=True, nullable=False)
    key = db.Column(db.String(500), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<ApiKey {self.service}>'


class AuditLog(db.Model):
    """Audit log for tracking activities"""
    __tablename__ = 'audit_logs'

    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(100), nullable=False)
    resource_type = db.Column(db.String(50), nullable=False)
    resource_id = db.Column(db.String(100), nullable=False)
    details = db.Column(db.JSON, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def __repr__(self):
        return f'<AuditLog {self.id}>'
