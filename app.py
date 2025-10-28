from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from models import db, Domain
from whois_service import WhoisService
from datetime import datetime, timedelta
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///domains.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Veritabanını oluştur
with app.app_context():
    db.create_all()

@app.route('/')
def index():
    """Ana sayfa - Domain listesi"""
    search = request.args.get('search', '').strip()
    filter_days = request.args.get('filter', 'all')
    
    # Temel sorgu
    query = Domain.query
    
    # Arama filtresi
    if search:
        query = query.filter(Domain.domain_name.contains(search))
    
    # En son eklenenler en üstte (created_at'e göre azalan sıralama)
    domains = query.order_by(Domain.created_at.desc()).all()
    
    # Gün filtreleme (Python tarafında)
    if filter_days != 'all':
        try:
            max_days = int(filter_days)
            domains = [d for d in domains if d.days_until_expiration() is not None and d.days_until_expiration() <= max_days]
        except ValueError:
            pass
    
    return render_template('index.html', domains=domains, search=search, filter=filter_days)

@app.route('/whois', methods=['GET', 'POST'])
def whois_lookup():
    """WHOIS sorgulama ve domain ekleme"""
    if request.method == 'POST':
        domain_name = request.form.get('domain_name', '').strip().lower()
        
        if not domain_name:
            flash('Domain adı giriniz!', 'danger')
            return redirect(url_for('whois_lookup'))
        
        # Domain zaten var mı kontrol et
        existing = Domain.query.filter_by(domain_name=domain_name).first()
        if existing:
            flash(f'{domain_name} zaten kayıtlı!', 'warning')
            return redirect(url_for('index'))
        
        # WHOIS sorgusu
        flash('WHOIS sorgusu yapılıyor, lütfen bekleyin...', 'info')
        whois_data = WhoisService.query_domain(domain_name)
        
        if not whois_data['success']:
            flash(f'WHOIS sorgusu başarısız: {whois_data.get("error", "Bilinmeyen hata")}', 'danger')
            return render_template('whois.html', domain_name=domain_name)
        
        # Veritabanına kaydet
        new_domain = Domain(
            domain_name=whois_data['domain_name'],
            renewal_date=whois_data['expiration_date'] or datetime.now().date() + timedelta(days=365),
            hosting_provider='WHOIS\'ten alındı',
            registrar=whois_data['registrar'],
            creation_date=whois_data['creation_date'],
            expiration_date=whois_data['expiration_date'],
            name_servers=whois_data['name_servers'],
            status=whois_data['status'],
            notes=f"WHOIS sorgusu ile eklendi - {datetime.now().strftime('%d.%m.%Y %H:%M')}"
        )
        
        try:
            db.session.add(new_domain)
            db.session.commit()
            flash(f'{domain_name} başarıyla eklendi!', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            db.session.rollback()
            flash(f'Veritabanı hatası: {str(e)}', 'danger')
    
    return render_template('whois.html')


@app.route('/refresh/<int:id>')
def refresh_whois(id):
    """Domain için WHOIS bilgilerini yenile"""
    domain = Domain.query.get_or_404(id)
    
    whois_data = WhoisService.query_domain(domain.domain_name)
    
    if whois_data['success']:
        domain.registrar = whois_data['registrar']
        domain.expiration_date = whois_data['expiration_date']
        domain.name_servers = whois_data['name_servers']
        domain.status = whois_data['status']
        if whois_data['expiration_date']:
            domain.renewal_date = whois_data['expiration_date']
        
        try:
            db.session.commit()
            flash(f'{domain.domain_name} WHOIS bilgileri güncellendi!', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Güncelleme hatası: {str(e)}', 'danger')
    else:
        flash(f'WHOIS sorgusu başarısız: {whois_data.get("error", "Bilinmeyen hata")}', 'danger')
    
    return redirect(url_for('index'))


@app.route('/api/domains')
def api_domains():
    """AJAX için domain listesi API"""
    search = request.args.get('search', '').strip()
    sort_by = request.args.get('sort', 'newest')  # newest, oldest, expiring_soon, expiring_late
    registrar = request.args.get('registrar', 'all')
    status_filter = request.args.get('status', 'all')  # all, safe, warning, danger, expired
    days_min = request.args.get('days_min', type=int)
    days_max = request.args.get('days_max', type=int)
    
    # Temel sorgu
    query = Domain.query
    
    # Arama filtresi
    if search:
        query = query.filter(Domain.domain_name.contains(search))
    
    # Registrar filtresi
    if registrar and registrar != 'all':
        query = query.filter(Domain.registrar == registrar)
    
    # Tüm domainleri al
    domains = query.all()
    
    # Python tarafında filtreleme ve sıralama
    filtered_domains = []
    for d in domains:
        days = d.days_until_expiration()
        
        # Durum filtresi
        if status_filter != 'all':
            if status_filter == 'expired' and (days is None or days >= 0):
                continue
            elif status_filter == 'danger' and (days is None or days < 0 or days > 30):
                continue
            elif status_filter == 'warning' and (days is None or days < 31 or days > 90):
                continue
            elif status_filter == 'safe' and (days is None or days <= 90):
                continue
        
        # Gün aralığı filtresi
        if days is not None:
            if days_min is not None and days < days_min:
                continue
            if days_max is not None and days > days_max:
                continue
        
        filtered_domains.append(d)
    
    # Sıralama
    if sort_by == 'newest':
        filtered_domains.sort(key=lambda x: x.created_at, reverse=True)
    elif sort_by == 'oldest':
        filtered_domains.sort(key=lambda x: x.created_at)
    elif sort_by == 'expiring_soon':
        filtered_domains.sort(key=lambda x: (x.days_until_expiration() if x.days_until_expiration() is not None else 999999))
    elif sort_by == 'expiring_late':
        filtered_domains.sort(key=lambda x: (x.days_until_expiration() if x.days_until_expiration() is not None else -1), reverse=True)
    elif sort_by == 'name_asc':
        filtered_domains.sort(key=lambda x: x.domain_name)
    elif sort_by == 'name_desc':
        filtered_domains.sort(key=lambda x: x.domain_name, reverse=True)
    
    # JSON formatına çevir
    result = []
    for d in filtered_domains:
        days = d.days_until_expiration()
        result.append({
            'id': d.id,
            'domain_name': d.domain_name,
            'renewal_date': d.renewal_date.strftime('%d.%m.%Y') if d.renewal_date else '-',
            'days_until_expiration': days,
            'status_class': d.get_status_class(),
            'registrar': d.registrar or '-',
            'hosting_provider': d.hosting_provider or '-',
            'creation_date': d.creation_date.strftime('%d.%m.%Y') if d.creation_date else '-',
            'status': d.status[:30] + '...' if d.status and len(d.status) > 30 else (d.status or '-')
        })
    
    return jsonify(result)


@app.route('/api/registrars')
def api_registrars():
    """Tüm unique registrar'ları döndür"""
    registrars = db.session.query(Domain.registrar).distinct().filter(Domain.registrar.isnot(None)).all()
    return jsonify([r[0] for r in registrars if r[0]])

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
