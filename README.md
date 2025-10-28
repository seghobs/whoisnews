# 🌐 Domain Yönetim Sistemi v2.0

Flask tabanlı, WHOIS otomatik sorgulama özellikli, dark gradient temalı domain takip sistemi.

## ✨ Özellikler

- 🔍 **Otomatik WHOIS Sorgulama**: Domain bilgilerini manuel girmek yerine otomatik çekme
- 💾 **SQLite Veritabanı**: Hafif ve taşınabilir
- 🎨 **Dark Gradient Tema**: Modern, mor-mavi gradient tasarım
- 📊 **Süre Takibi**: Renkli uyarılarla domain bitiş tarihlerini takip
- 🔄 **WHOIS Yenileme**: Kayıtlı domainler için WHOIS bilgilerini güncelleme
- 📱 **Responsive**: Mobil uyumlu tasarım
- 🔔 **Görsel Geri Bildirimler**: Bootstrap 5 ile modern UI/UX

## 🚀 Kurulum

### 1. Gereksinimleri Yükleyin

```bash
pip install -r requirements.txt
```

### 2. Uygulamayı Başlatın

```bash
python app.py
```

### 3. Tarayıcıda Açın

```
http://localhost:5000
```

## 📋 Kullanım

### WHOIS ile Domain Ekleme

1. "WHOIS Sorgula" menüsüne gidin
2. Domain adını girin (örn: `google.com`)
3. Otomatik WHOIS sorgusu yapılır
4. Domain bilgileri veritabanına kaydedilir

### Domain Yönetimi

- **Listele**: Ana sayfada tüm domainleri görüntüleyin
- **Filtrele**: 30/90 gün içinde dolacak domainleri filtreleyin
- **Ara**: Domain adına göre arama yapın
- **Düzenle**: Domain bilgilerini güncelleyin
- **WHOIS Yenile**: Güncel WHOIS bilgilerini çekin
- **Sil**: Domaini veritabanından kaldırın

## 🎨 Tema Özellikleri

- **Renk Paleti**:
  - 🟣 Mor (#a855f7) - Ana vurgu
  - 🔵 Mavi (#3b82f6) - İkincil vurgu
  - ⚫ Dark gradient arka plan

- **Durum Renkleri**:
  - 🟢 Yeşil: 90+ gün güvende
  - 🟠 Turuncu: 31-90 gün arası
  - 🔴 Kırmızı: 0-30 gün (kritik)
  - ⚫ Siyah: Süresi dolmuş

## 📦 Proje Yapısı

```
domains/
├── app.py                  # Ana Flask uygulaması
├── models.py               # SQLite veritabanı modelleri
├── whois_service.py        # WHOIS sorgulama servisi
├── config.py               # Yapılandırma
├── requirements.txt        # Python bağımlılıkları
├── templates/              # HTML şablonları
│   ├── base.html          # Ana layout
│   ├── index.html         # Domain listesi
│   ├── whois.html         # WHOIS sorgulama
│   └── edit.html          # Domain düzenleme
├── static/
│   └── css/
│       └── style.css      # Dark gradient tema
└── domains.db             # SQLite veritabanı (otomatik oluşur)
```

## 🔧 Teknolojiler

- **Backend**: Flask 3.0
- **Veritabanı**: SQLite + Flask-SQLAlchemy
- **WHOIS**: python-whois 0.9.4
- **Frontend**: Bootstrap 5.3.3 + Bootstrap Icons
- **Tema**: Custom CSS (Dark Gradient)

## ⚙️ Yapılandırma

`app.py` dosyasında değiştirebilirsiniz:

```python
app.config['SECRET_KEY'] = 'your-secret-key'  # Production'da değiştirin
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///domains.db'
```

## 🔒 Güvenlik Notları

- Production ortamında `SECRET_KEY`'i değiştirin
- HTTPS kullanın
- Gerekirse authentication ekleyin

## 📝 Notlar

- WHOIS sorguları 2-5 saniye sürebilir
- Bazı TLD'ler için WHOIS bilgileri sınırlı olabilir
- İnternet bağlantısı gerektirir (WHOIS için)

## 🆚 Eski Versiyon Farkları

| Özellik | v1.0 (PHP) | v2.0 (Flask) |
|---------|------------|--------------|
| Manuel Ekleme | ✅ | ❌ |
| WHOIS Otomatik | ❌ | ✅ |
| Veritabanı | MySQL | SQLite |
| Tema | Light | Dark Gradient |
| WHOIS Yenileme | ❌ | ✅ |

## 📄 Lisans

Bu proje açık kaynaklıdır ve özgürce kullanılabilir.

## 🤝 Katkıda Bulunma

Pull request'ler kabul edilir. Büyük değişiklikler için önce issue açın.

---

**Geliştirici Notu**: PHP versiyonundan Flask'a dönüştürülmüş, WHOIS otomasyonu ve modern dark gradient tema eklenmiştir.
