<div align="center">

# 🛠️ Maakit

**OSINT odaklı çok amaçlı etik hackleme & keşif aracı — v2.0.0**

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Dependencies](https://img.shields.io/badge/Dependencies-ZERO-success)
![Version](https://img.shields.io/badge/Version-2.0.0-blue)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)

**Maakit** açık kaynak istihbaratı (OSINT) ağırlıklı, tek komutla çalışan çok modüllü bir güvenlik keşif aracıdır.
8 kategori altında **40 araç**: kullanıcı adı izleme, e-posta/telefon/IP/alan adı analizi, subdomain keşfi, port tarama,
web keşif, dizin fuzz, SSL/TLS analizi, hash analizi, şifre üretici, wordlist üretici ve **Discord / Instagram / TikTok / GitHub** modülleri.
Tamamı **sıfır harici bağımlılıkla** (yalnızca Python standart kütüphanesi) çalışır.

> ⚠️ **Yalnızca yetkili güvenlik testleri, kendi varlıklarınız ve eğitim amaçları için kullanın.**
> Hedef sisteme yönelik yetkisiz tarama/keşif yapmak çoğu ülkede yasadışıdır. Sorumluluk kullanıcıdadır.

</div>

## ✨ Özellikler

| Kategori | Araçlar |
|---|---|
| 🔍 **OSINT** | Kullanıcı adı arama (87+ platform), e-posta OSINT, telefon OSINT, IP OSINT, alan adı OSINT, subdomain keşfi, kısa URL açma |
| 🌐 **RECON** | Port tarama, web keşif, dizin fuzz, SSL/TLS bilgisi, DNS sorgu, MAC vendor, HTTP başlıkları |
| 🧰 **TOOLS** | Hash tanımlama + lookup, şifre üretici, wordlist üretici, decoder, pwned şifre kontrolü, şifre gücü, metin hash |
| 💬 **DISCORD** ⭐ | Token bilgisi, kullanıcı lookup, davet bilgisi, webhook bilgi/send, bot kontrol |
| 📸 **INSTAGRAM** ⭐ | Profil bilgisi (takipçi/takip, gönderi, bio), kullanıcı varlık kontrolü |
| 🎵 **TIKTOK** ⭐ | Profil bilgisi, kullanıcı varlık kontrolü |
| 🐙 **GITHUB** | Whoami, kullanıcı, repo, **star kontrol**, repo e-posta, org, repo arama, kullanıcı repoları |
| 📄 **RAPOR** | Rapor kaydetme / çıkış |

### ⭐ Star Kapısı (Star Gate)

Discord, Instagram ve TikTok kategorileri **yıldız gerektirir**:
[github.com/muhammetatillaltan-official/maakit](https://github.com/muhammetatillaltan-official/maakit) deposuna
yıldız vermiş bir GitHub hesabıyla çalışır. Akış şöyledir:

1. Araç bir **GitHub token** ister (`MAAKIT_GITHUB_TOKEN` ortam değişkeni veya etkileşimli giriş).
2. Token doğrulanır ve hesabın repoyu yıldızlayıp yıldızlamadığı kontrol edilir
   (fine-grained PAT'ler için sayfalı `/user/starred` ve `/repos/.../stargazers` yedek yolları kullanılır).
3. Yıldız doğrulanırsa araç açılır; doğrulanamazsa işlem reddedilir.

GitHub token'ı yalnızca doğrulama için kullanılır, hiçbir yere gönderilmez veya kaydedilmez.

## 📦 Kurulum

### PyPI'den (önerilen)

```bash
pip install maakit
maakit version        # v2.0.0 yazdırmalı
```

### Kaynaktan

```bash
git clone https://github.com/muhammetatillaltan-official/maakit.git
cd maakit
pip install .
# veya geliştirme modu:
pip install -e .
```

### Bağımlılıksız çalıştırma

```bash
python run.py          # menüyü başlatır
python -m maakit user <kullanici>
```

## 🚀 Kullanım

### İnteraktif Menü

```bash
maakit
```

40 seçenekli menü açılır: `1-40` arası seçim yapın, `exit` ile çıkın.

### CLI Örnekleri

```bash
# OSINT
maakit user elonmusk              # 87+ platformda kullanıcı adı ara
maakit email ornek@mail.com       # e-posta OSINT
maakit phone +905551234567        # telefon OSINT
maakit ip 8.8.8.8                 # IP OSINT
maakit domain ornek.com           # DNS + WHOIS
maakit subdomain ornek.com        # subdomain keşfi (crt.sh + brute)
maakit unshorten https://t.co/x   # kısa URL aç

# RECON
maakit ports 192.168.1.1          # yaygın 20 port tara
maakit ports 192.168.1.1 22,80,443
maakit web https://ornek.com      # web keşif
maakit fuzz https://ornek.com     # dizin fuzz
maakit ssl ornek.com 443          # SSL/TLS bilgisi
maakit dns ornek.com MX           # DNS kaydı
maakit mac 00:11:22:AA:BB:CC      # MAC vendor
maakit headers https://ornek.com  # HTTP başlıkları

# TOOLS
maakit hashid 5f4dcc3b5aa765d61d8327deb882cf99
maakit pwned sifre123             # ihlal edilmiş şifre kontrolü
maakit passwd 20                  # 20 karakterlik şifre üret
maakit strength Parola!2024       # şifre gücü analizi
maakit hashtext merhaba           # metin hash (MD5/SHA1/SHA256...)
maakit wordlist ali,2024          # wordlist üret
maakit decode aGVsbG8=            # base64/url/hex/rot13/base32/binary

# GITHUB
maakit github whoami
maakit github repo muhammetatillaltan-official/maakit
maakit github user muhammetatillaltan-official
maakit github star                 # repoyu yıldızladınız mı?
maakit github emails muhammetatillaltan-official/maakit

# DISCORD / INSTAGRAM / TIKTOK (⭐ STAR GEREKLİ)
maakit discord token <token>
maakit discord webhook <url|id/token>
maakit insta info <kullanici>
maakit tiktok info <kullanici>
```

### Star gerektiren kategoriler için token

```bash
# Windows (PowerShell)
$env:MAAKIT_GITHUB_TOKEN="github_pat_..."
# Linux / macOS
export MAAKIT_GITHUB_TOKEN="github_pat_..."
```

## 📁 Proje Yapısı

```
maakit/
├── __init__.py     # v2.0.0
├── __main__.py     # menü + CLI + star kapısı
├── core.py         # renkler, HTTP yardımcıları, rapor
├── osint.py        # 87+ platform kullanıcı/email/phone/ip/domain
├── recon.py        # subdomain, port, web, fuzz, ssl, dns, mac, headers
├── tools.py        # hash, şifre, wordlist, decode, strength
├── github.py       # GitHub API + 3 katmanlı star kontrol
├── discord.py      # Discord API
├── insta.py        # Instagram API (web profil)
└── tiktok.py       # TikTok (rehidrasyon verisi)
```

## 🧪 Yayınlama (PyPI)

```bash
pip install build twine
python -m build
twine upload dist/*
```

## 📄 Lisans

[MIT](LICENSE) — serbestçe kullanın, geliştirin, paylaşın. ⭐ vererek destek olun!
