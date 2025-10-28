from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Domain(db.Model):
    __tablename__ = 'domains'
    
    id = db.Column(db.Integer, primary_key=True)
    domain_name = db.Column(db.String(255), unique=True, nullable=False)
    renewal_date = db.Column(db.Date, nullable=False)
    hosting_provider = db.Column(db.String(255))
    registrar = db.Column(db.String(255))  # WHOIS'ten gelecek
    creation_date = db.Column(db.Date)  # WHOIS'ten gelecek
    expiration_date = db.Column(db.Date)  # WHOIS'ten gelecek
    name_servers = db.Column(db.Text)  # WHOIS'ten gelecek
    status = db.Column(db.String(100))  # WHOIS'ten gelecek
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Domain {self.domain_name}>'
    
    def days_until_expiration(self):
        """Kalan gün hesaplama"""
        if not self.renewal_date:
            return None
        delta = self.renewal_date - datetime.now().date()
        return delta.days
    
    def get_status_class(self):
        """Durum renk sınıfı"""
        days = self.days_until_expiration()
        if days is None:
            return 'secondary'
        if days < 0:
            return 'expired'
        elif days <= 30:
            return 'danger'
        elif days <= 90:
            return 'warning'
        else:
            return 'safe'
