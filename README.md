<div align="center">

# 🛠️ Maakit — Multi-Tool

**OSINT • Sosyal Medya • Recon • Discord Webhook • GitHub — tek araçta 66 modül — v3.0.0**

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Dependencies](https://img.shields.io/badge/Dependencies-ZERO-success)
![Version](https://img.shields.io/badge/Version-3.0.0-blue)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)

**Maakit**, tek komutla çalışan, sıfır harici bağımlılıkla (yalnızca Python standart kütüphanesi) 66 aracı bir araya getiren **çok amaçlı bir multi-tool'dur**:
kullanıcı adı izleme (87+ platform), **20+ sosyal medya platformu keşfi**, e-posta/telefon/IP/alan adı analizi, subdomain keşfi, port tarama,
web keşif, dizin fuzz, SSL/TLS analizi, hash/şifre araçları ve **Discord Webhook araçları (Fast URL Sniper + URL Swapper)**.

> ⚠️ **Yalnızca yetkili güvenlik testleri, kendi varlıklarınız ve eğitim amaçları için kullanın.**
> Hedef sisteme yönelik yetkisiz tarama/keşif yapmak çoğu ülkede yasadışıdır. Sorumluluk kullanıcıdadır.

</div>

## ✨ Özellikler

| Kategori | Araçlar |
|---|---|
| 🔍 **OSINT** | Kullanıcı adı arama (87+ platform), e-posta OSINT, telefon OSINT, IP OSINT, alan adı OSINT, subdomain keşfi, kısa URL açma, breach taraması |
| 📱 **SOSYAL MEDYA (20+)** | Instagram, TikTok, YouTube, X/Twitter, Reddit, Telegram, Snapchat, WhatsApp, Pinterest, Twitch, Steam, Spotify, GitLab, LinkedIn, Facebook, Threads, Tumblr, VK, Bluesky, SoundCloud, Vimeo + **toplu tarama** |
| 🌐 **RECON** | Port tarama, web keşif, dizin fuzz, SSL/TLS bilgisi, DNS sorgu, MAC vendor, HTTP başlıkları |
| 🧰 **TOOLS** | Hash tanımlama + lookup, şifre üretici, wordlist üretici, decoder, pwned şifre kontrolü, şifre gücü, metin hash |
| 💬 **DISCORD** ⭐ | Token bilgisi, kullanıcı lookup, davet analizi, webhook bilgi/gönder/sil/embed, bot kontrol, **⚡ Fast URL Sniper**, **🔁 URL Swapper** |
| 🐙 **GITHUB** | Whoami, kullanıcı, repo, star kontrol, repo e-posta, org, repo arama, kullanıcı repoları |
| ⚙️ **TEKNİK** | Proxy, thread, delay, timeout, çıktı formatı (text/json), verbose, rapor kaydetme |

### 🔌 Teknik Ayarlar (Teknik Seçenekler)

Global ayarlar `config` ile görüntülenir/değiştirilir veya komut satırında bayrak olarak verilir:

| Ayar | Varsayılan | Açıklama |
|---|---|---|
| `timeout` | 12 sn | HTTP zaman aşımı |
| `threads` | 16 | Paralel iş parçacığı sayısı (tarama/sniper) |
| `delay` | 0.0 sn | İstekler arası bekleme (rate-limit koruması) |
| `proxy` | yok | HTTP proxy (`http://ip:port` veya kullanıcı:şifre@ip:port) |
| `output` | text | Rapor/çıktı formatı (`text` / `json`) |
| `verbose` | kapalı | Ayrıntılı canlı çıktı |

```bash
maakit config                  # mevcut ayarlar
maakit config set threads 32   # thread sayısını değiştir
maakit config set proxy http://127.0.0.1:8080
maakit --threads 32 --delay 0.1 user elonmusk   # tek komutluk bayraklar
```

### ⭐ Star Kapısı (Star Gate)

Discord, Instagram ve TikTok kategorileri **yıldız gerektirir**:
[github.com/muhammetatillaltan-official/maakit](https://github.com/muhammetatillaltan-official/maakit) deposuna
yıldız vermiş bir GitHub hesabıyla çalışır. **Repo sahibi hesap otomatik geçer.**

Akış: GitHub token istenir → doğrulanır → yıldız kontrolü yapılır (3 katmanlı: direkt `/user/starred`,
sayfalı liste, stargazers fallback) → onaylanırsa araç açılır. Token hiçbir yere gönderilmez veya kaydedilmez.

```bash
# Windows (PowerShell)
$env:MAAKIT_GITHUB_TOKEN="github_pat_..."
# Linux / macOS
export MAAKIT_GITHUB_TOKEN="github_pat_..."
```

### 🎯 Discord Fast URL Sniper (Webhook Bildirimli)

Discord sunucu **davet/vanity kodlarını** hızlıca dener: `404 = MÜSAİT` (alınabilir), `200 = dolu`, `429 = hız sınırı` (otomatik bekler).
Müsait bulunan kodlar ekranda gösterilir ve webhook'a embed olarak bildirilir.

```bash
# Desen üretimi: maakit{4} -> maakit0000..maakit9999
maakit discord sniper https://discord.com/api/webhooks/ID/TOKEN "maakit{4}" --threads 20 --delay 0.05 --out bulunan.txt

# Wordlist dosyası ile (satır başına kod)
maakit discord sniper https://discord.com/api/webhooks/ID/TOKEN kodlar.txt --threads 30

# Manuel kodlar
maakit discord sniper "abc123,xyz789,kod1" --silent

# Webhook'suz, yalnızca ekran
maakit discord sniper "{4}" --threads 8 --delay 0.1
```

### 🔁 Discord URL Swapper (Webhook Link Değiştirici)

Metin/dosyadaki Discord davet linklerini (veya herhangi bir alan adını) kendi URL'nize taşır ve sonucu webhook'a gönderir.
Invite modunda kodlar korunur: `discord.gg/abc123` → `https://site.com/abc123`.

```bash
# Discord davet linklerini değiştir ve webhook'a gönder
maakit discord swap https://discord.com/api/webhooks/ID/TOKEN mesaj.txt --mode invite --replace https://site.com

# Belirli bir alan adının tüm linklerini değiştir
maakit discord swap WH "https://eski.site/a https://eski.site/b" --mode domain --find eski.site --replace https://yeni.site

# Tüm http(s) linklerini değiştir
maakit discord swap WH "https://a.com https://b.com" --mode any --replace https://tek.link --out sonuc.txt
```

### 📱 Sosyal Medya Modülleri

| Platform | Bilgi | Kontrol | Platform | Bilgi | Kontrol |
|---|---|---|---|---|---|
| Instagram ⭐ | ✅ | ✅ | Steam | ✅ | ✅ |
| TikTok ⭐ | ✅ | ✅ | Spotify | ✅ | ✅ |
| YouTube | ✅ (abone/video) | ✅ | GitLab | ✅ (API) | ✅ |
| X/Twitter | ✅ | ✅ | LinkedIn | — | ✅ |
| Reddit | ✅ (karma/tarih) | ✅ | Facebook | — | ✅ |
| Telegram | ✅ (abone/bio) | ✅ | Threads | — | ✅ |
| Snapchat | — | ✅ | Tumblr | — | ✅ |
| WhatsApp | — | ✅ | VK | — | ✅ |
| Pinterest | ✅ | ✅ | Bluesky | ✅ (API) | ✅ |
| Twitch | ✅ | ✅ | SoundCloud / Vimeo | ✅ | ✅ |

```bash
maakit bulk elonmusk                          # 30+ platformda tek seferde ara
maakit social telegram info linux             # Telegram kanal bilgisi
maakit social reddit check elonmusk           # Reddit hesap kontrolü
maakit social youtube info pewdiepie          # YouTube kanal bilgisi
maakit social <platform> <info|check> <kullanici>
```

## 📦 Kurulum

```bash
# Kaynaktan
git clone https://github.com/muhammetatillaltan-official/maakit.git
cd maakit
pip install .
# veya bağımlılıksız çalıştırma:
python run.py          # menü
python -m maakit help  # yardım
```

## 🚀 Kullanım

```bash
maakit                          # 66 seçenekli interaktif menü
maakit user elonmusk            # kullanıcı adı OSINT
maakit email ornek@mail.com
maakit phone +905551234567
maakit ip 8.8.8.8
maakit domain ornek.com
maakit subdomain ornek.com
maakit ports 192.168.1.1 22,80,443
maakit web https://ornek.com
maakit fuzz https://ornek.com
maakit ssl ornek.com 443
maakit dns ornek.com MX
maakit mac 00:11:22:AA:BB:CC
maakit headers https://ornek.com
maakit hashid 5f4dcc3b5aa765d61d8327deb882cf99
maakit pwned sifre123
maakit passwd 20
maakit strength Parola!2024
maakit hashtext merhaba
maakit wordlist ali,2024
maakit decode aGVsbG8=
maakit github whoami
maakit github repo muhammetatillaltan-official/maakit
maakit discord webhook <url|id/token>
maakit insta info <kullanici>    # ⭐
maakit tiktok info <kullanici>   # ⭐
```

## 📁 Proje Yapısı

```
maakit/
├── __init__.py     # v3.0.0
├── __main__.py     # banner + 66 araçlık menü + CLI + star kapısı + config
├── core.py         # renkler, konfigürasyon, proxy destekli HTTP, rapor
├── osint.py        # 87+ platform kullanıcı/email/phone/ip/domain/breach
├── social.py       # 20+ sosyal medya platformu (bilgi + kontrol + toplu tarama)
├── recon.py        # subdomain, port, web, fuzz, ssl, dns, mac, headers
├── tools.py        # hash, şifre, wordlist, decode, strength
├── github.py       # GitHub API + 3 katmanlı star kontrol
├── discord.py      # Discord API + webhook sniper/swapper/delete/embed
├── insta.py        # Instagram (web profil + API)
└── tiktok.py       # TikTok (rehidrasyon verisi)
```

## 📄 Lisans

[MIT](LICENSE) — serbestçe kullanın, geliştirin, paylaşın. ⭐ vererek destek olun!
