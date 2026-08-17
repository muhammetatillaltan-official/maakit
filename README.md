<div align="center">

# 🛠️ Maakit

**OSINT odaklı çok amaçlı etik hackleme & keşif aracı**

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Dependencies](https://img.shields.io/badge/Dependencies-ZERO-success)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)

**Maakit**, açık kaynak istihbaratı (OSINT) ağırlıklı, tek komutla çalışan çok modüllü bir güvenlik keşif aracıdır.
Kullanıcı adı izleme, e-posta/telefon/IP/alan adı analizi, subdomain keşfi, port tarama, web keşif, dizin fuzz,
hash analizi, sifre uretici ve wordlist uretici gibi 14+ modulu **sifir harici bagimlilikla** (yalnizca Python stdlib) barindirir.

> ⚠️ **Yalnizca yetkili guvenlik testleri, kendi varliklariniz ve egitim amaclari icin kullanin.**
> Hedef sisteme yonelik yetkisiz tarama/kesif yapmak cogu ulkede yasadisidir. Sorumluluk kullanicidadir.

</div>

---

## ✨ Özellikler (Modüller)

### 🔍 OSINT (Öncelikli)
| # | Modül | Açıklama |
|---|-------|----------|
| 1 | `user` | Kullanıcı adını **60+ platformda** arar (GitHub, Reddit, X, Instagram, TikTok, Steam, Twitch, Telegram, HackerOne, TryHackMe, HTB...) |
| 2 | `email` | E-posta formatı, MX kayıtları, Gravatar hesabı, Google dork ipuçları ve **HIBP breach kontrolü** |
| 3 | `phone` | Numara doğrulama, ülke/operatör/hat tipi tespiti (Veriphone API) + yerel analiz |
| 4 | `ip` | IP geolocation: ülke, şehir, ISP, ASN, koordinat, proxy/hosting tespiti (ip-api.com) |
| 5 | `domain` | DNS kayıtları (A/AAAA/MX/NS/TXT/CNAME/SOA) + **WHOIS** sorgusu |
| 6 | `subdomain` | **crt.sh** sertifika günlüğü + 170+ kelimelik brute-force ile alt alan adı keşfi |
| 14 | `pwned` | Şifrenin bilinen ihlallerde olup olmadığını **k-anonimlik** ile kontrol (PwnedPasswords) |

### 🧭 RECON / TARAMA
| # | Modül | Açıklama |
|---|-------|----------|
| 7 | `ports` | 50+ yaygın portta hızlı TCP connect taraması (threaded) |
| 8 | `web` | HTTP başlıkları, **güvenlik başlıkları eksiklikleri** (CSP/HSTS/XFO...), teknoloji tespiti, robots.txt analizi, cookie güvenliği |
| 9 | `fuzz` | 100+ ortak dizin/dosya yolu kontrolü (admin, .git/config, .env, phpmyadmin...) |

### 🧰 TOOLS
| # | Modül | Açıklama |
|---|-------|----------|
| 10 | `hashid` | Hash tipi tespiti (MD5, SHA-1/256/512, bcrypt, Django, WordPress phpass...) |
| 11 | `passwd` | Kriptografik olarak güvenli şifre üretici (entropi bilgisiyle) |
| 12 | `wordlist` | Anahtar kelimelerden kişiselleştirilmiş wordlist üretimi (leet + yıl kombinasyonları) |
| 13 | `decode` | Base64 / URL / HEX / HTML entity çözücü |

---

## 🚀 Kurulum

```bash
# 1. Depoyu klonla
git clone https://github.com/muhammetatillaltan-official/maakit.git
cd maakit

# 2. Çalıştır (bağımlılık YOK, kurulum GEREKMEZ)
python run.py --help

# veya modül olarak:
python -m maakit user <kullanici_adi>
```

İsteğe bağlı global kurulum:

```bash
pip install .          # maakit komutu terminale eklenir
```

**Gereksinimler:** Python 3.8+ — harici paket gerekmez. Windows / Linux / macOS'ta çalışır.

---

## 📖 Kullanım

### Interaktif Menü
```bash
python run.py
```
Menüden 1-16 arası modül seç, hedefi gir, sonuçları incele.

### Komut Satırı
```bash
python run.py user <kullaniciadi>        # 60+ platformda kullanici adi ara
python run.py email <eposta@example.com> # e-posta OSINT + breach
python run.py phone <+905551234567>      # telefon analizi
python run.py ip <IP_veya_host>          # konum/ISP/ASN
python run.py domain <example.com>       # DNS + WHOIS
python run.py subdomain <example.com>    # crt.sh + brute-force
python run.py ports <host> [80,443]      # port tarama
python run.py web <url>                  # header/teknoloji/robots
python run.py fuzz <url>                 # dizin fuzz
python run.py hashid <hash>              # hash tipi tespiti
python run.py pwned <sifre>              # sifre ihlal kontrolu
python run.py passwd 20                  # 20 karakterlik guclu sifre
python run.py wordlist "ali,ayse,1995" wordlist.txt
python run.py decode <base64_metin>
python run.py save                       # raporu kaydet
```

### Örnek Çıktı
```
[+] 5 platformda bulundu:
   GitHub            https://github.com/example
   Reddit            https://www.reddit.com/user/example
   ...
[+] Ulke: Turkiye (TR)
[+] ISP: Turk Telekom
[-] X-Frame-Options eksik -> Clickjacking riski
```

---

## 🧪 Uçtan Uca Örnek Senaryo

```bash
# 1. Kullanıcı adından başla
python run.py user johndoe

# 2. Bulunan e-postayı analiz et (HIBP_API_KEY=... python run.py email jd@example.com)
python run.py email jd@example.com

# 3. Alan adını incele
python run.py domain example.com
python run.py subdomain example.com

# 4. Web sunucusunu tara
python run.py web example.com
python run.py ports example.com
python run.py fuzz example.com
```

---

## 🔑 Opsiyonel API Anahtarları

| Değişken | Modül | Nereden |
|----------|-------|---------|
| `HIBP_API_KEY` | `email` → breach kontrolü | [haveibeenpwned.com/API](https://haveibeenpwned.com/API/Key) |

```bash
export HIBP_API_KEY="gizli-anahtar"
```
Anahtar olmadan diğer tüm modüller tam çalışır; yalnızca HIBP atlanır.

---

## 🗂️ Proje Yapısı

```
maakit/
├── maakit/
│   ├── __init__.py      # paket bilgisi
│   ├── __main__.py      # giriş, CLI, interaktif menü
│   ├── core.py          # renkler, HTTP, DNS-over-HTTPS, rapor
│   ├── osint.py         # kullanıcı adı/e-posta/telefon/IP/domain/WHOIS/pwned
│   ├── recon.py         # subdomain, port tarama, web keşif, dizin fuzz
│   └── tools.py         # hash id, şifre/wordlist üretici, decoder
├── run.py               # tek dosyalık başlatıcı
├── setup.py             # pip install . desteği
├── requirements.txt     # (sıfır zorunlu bağımlılık)
└── README.md
```

---

## 🛡️ Yasal Uyarı (Disclaimer)

Bu araç **eğitim ve yetkili güvenlik testleri** için geliştirilmiştir.
- Yalnızca **sahibi olduğunuz** veya test için **yazılı izin aldığınız** sistemlerde kullanın.
- OSINT verileri genellikle herkese açık kaynaklardan gelir; yine de yerel yasalara uyun.
- Bu aracın kötüye kullanımından doğacak zararlardan geliştirici sorumlu değildir.

---

## 📜 Lisans

[MIT](LICENSE) © 2026 Maakit

## ⭐ Katkı

Beğendiysen ⭐ ver, hata bulursan Issue aç, geliştirmek istersen PR gönder!
