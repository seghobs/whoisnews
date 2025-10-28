import whois
from datetime import datetime

class WhoisService:
    """WHOIS sorgulama servisi"""
    
    @staticmethod
    def query_domain(domain_name):
        """
        Domain için WHOIS sorgusu yapar
        Returns: dict veya None
        """
        try:
            # WHOIS sorgusu
            w = whois.whois(domain_name)
            
            # Tarih formatlarını düzenle
            expiration_date = WhoisService._parse_date(w.expiration_date)
            creation_date = WhoisService._parse_date(w.creation_date)
            updated_date = WhoisService._parse_date(w.updated_date)
            
            # Name servers listesi
            name_servers = []
            if w.name_servers:
                if isinstance(w.name_servers, list):
                    name_servers = w.name_servers
                else:
                    name_servers = [str(w.name_servers)]
            
            # Status bilgisi
            status = []
            if w.status:
                if isinstance(w.status, list):
                    status = w.status
                else:
                    status = [str(w.status)]
            
            return {
                'domain_name': domain_name,
                'registrar': w.registrar if w.registrar else 'Bilinmiyor',
                'creation_date': creation_date,
                'expiration_date': expiration_date,
                'updated_date': updated_date,
                'name_servers': ', '.join(name_servers) if name_servers else 'Bilinmiyor',
                'status': ', '.join(status[:3]) if status else 'Bilinmiyor',  # İlk 3 status
                'success': True
            }
        except Exception as e:
            return {
                'domain_name': domain_name,
                'error': str(e),
                'success': False
            }
    
    @staticmethod
    def _parse_date(date_value):
        """Tarih formatını düzenle"""
        if not date_value:
            return None
        
        # Liste ise ilk elemanı al
        if isinstance(date_value, list):
            date_value = date_value[0]
        
        # Datetime ise date'e çevir
        if isinstance(date_value, datetime):
            return date_value.date()
        
        return date_value
