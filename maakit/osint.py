# -*- coding: utf-8 -*-
"""osint.py - kullanici adi, e-posta, telefon, IP, alan adi, whois, pwned, URL acma."""
import concurrent.futures as cf
import json
import os
import re
import socket
import urllib.error
import urllib.parse
import urllib.request

from . import core
from .core import C, err, info, log, ok, raw, title, warn

# ============================================================
# KULLANICI ADI ARAMA  (Sherlock benzeri, ~87 platform)
# ============================================================
USER_PLATFORMS = [
    ("GitHub",          "https://github.com/{u}", 200),
    ("GitLab",          "https://gitlab.com/{u}", 200),
    ("Codeberg",        "https://codeberg.org/{u}", 200),
    ("Bitbucket",       "https://bitbucket.org/{u}/", 200),
    ("SourceForge",     "https://sourceforge.net/u/{u}/", 200),
    ("Replit",          "https://replit.com/@{u}", 200),
    ("Reddit",          "https://www.reddit.com/user/{u}", 200),
    ("X/Twitter",       "https://twitter.com/{u}", 200),
    ("Threads",         "https://www.threads.net/@{u}", 200),
    ("Bluesky",         "https://bsky.app/profile/{u}", 200),
    ("Instagram",       "https://www.instagram.com/{u}", 200),
    ("TikTok",          "https://www.tiktok.com/@{u}", 200),
    ("YouTube",         "https://www.youtube.com/@{u}", 200),
    ("Twitch",          "https://www.twitch.tv/{u}", 200),
    ("Discord",         "https://discord.com/users/{u}", 404),
    ("Steam",           "https://steamcommunity.com/id/{u}", 200),
    ("Spotify",         "https://open.spotify.com/user/{u}", 200),
    ("SoundCloud",      "https://soundcloud.com/{u}", 200),
    ("Pinterest",       "https://www.pinterest.com/{u}", 200),
    ("Flickr",          "https://www.flickr.com/people/{u}", 200),
    ("Behance",         "https://www.behance.net/{u}", 200),
    ("Dribbble",        "https://dribbble.com/{u}", 200),
    ("DeviantArt",      "https://www.deviantart.com/{u}", 200),
    ("ArtStation",      "https://www.artstation.com/{u}", 200),
    ("VSCO",            "https://vsco.co/{u}/gallery", 200),
    ("Medium",          "https://medium.com/@{u}", 200),
    ("Dev.to",          "https://dev.to/{u}", 200),
    ("HackerNews",      "https://news.ycombinator.com/user?id={u}", 200),
    ("ProductHunt",     "https://www.producthunt.com/@{u}", 200),
    ("Keybase",         "https://keybase.io/{u}", 200),
    ("Telegram",        "https://t.me/{u}", 200),
    ("WhatsApp",        "https://wa.me/{u}", 200),
    ("VK",              "https://vk.com/{u}", 200),
    ("OK",              "https://ok.ru/{u}", 200),
    ("Facebook",        "https://www.facebook.com/{u}", 200),
    ("LinkedIn",        "https://www.linkedin.com/in/{u}", 200),
    ("Xing",            "https://www.xing.com/profile/{u}", 200),
    ("Mastodon.social", "https://mastodon.social/@{u}", 200),
    ("mstdn.social",    "https://mstdn.social/@{u}", 200),
    ("WordPress",       "https://{u}.wordpress.com", 200),
    ("Blogspot",        "https://{u}.blogspot.com", 200),
    ("Tumblr",          "https://{u}.tumblr.com", 200),
    ("Gravatar",        "https://gravatar.com/{u}", 200),
    ("Patreon",         "https://www.patreon.com/{u}", 200),
    ("Ko-fi",           "https://ko-fi.com/{u}", 200),
    ("BuyMeACoffee",    "https://www.buymeacoffee.com/{u}", 200),
    ("Etsy",            "https://www.etsy.com/shop/{u}", 200),
    ("ReverbNation",    "https://www.reverbnation.com/{u}", 200),
    ("Bandcamp",        "https://{u}.bandcamp.com", 200),
    ("Mixcloud",        "https://www.mixcloud.com/{u}", 200),
    ("Vimeo",           "https://vimeo.com/{u}", 200),
    ("VirusTotal",      "https://www.virustotal.com/ui/users/{u}/trusted_users", 200),
    ("HackerOne",       "https://hackerone.com/{u}", 200),
    ("Bugcrowd",        "https://bugcrowd.com/{u}", 200),
    ("PentesterLab",    "https://pentesterlab.com/profiles/{u}", 200),
    ("TryHackMe",       "https://tryhackme.com/p/{u}", 200),
    ("HackTheBox",      "https://app.hackthebox.com/users/{u}", 200),
    ("Root-Me",         "https://www.root-me.org/{u}", 200),
    ("CodeWars",        "https://www.codewars.com/users/{u}", 200),
    ("HackerRank",      "https://www.hackerrank.com/{u}", 200),
    ("LeetCode",        "https://leetcode.com/{u}/", 200),
    ("Codeforces",      "https://codeforces.com/profile/{u}", 200),
    ("Topcoder",        "https://profiles.topcoder.com/{u}", 200),
    ("Exercism",        "https://exercism.org/profiles/{u}", 200),
    ("StackOverflow",   "https://stackoverflow.com/users/{u}", 200),
    ("NPM",             "https://www.npmjs.com/~{u}", 200),
    ("PyPI",            "https://pypi.org/user/{u}/", 200),
    ("DockerHub",       "https://hub.docker.com/u/{u}", 200),
    ("GitBook",         "https://{u}.gitbook.io", 404),
    ("Roblox",          "https://www.roblox.com/user.aspx?username={u}", 200),
    ("Chess.com",       "https://www.chess.com/member/{u}", 200),
    ("Lichess",         "https://lichess.org/@/{u}", 200),
    ("Wattpad",         "https://www.wattpad.com/user/{u}", 200),
    ("Pastebin",        "https://pastebin.com/u/{u}", 200),
    ("AniList",         "https://anilist.co/user/{u}", 200),
    ("Kitsu",           "https://kitsu.app/users/{u}", 200),
    ("itch.io",         "https://{u}.itch.io", 200),
    ("Newgrounds",      "https://{u}.newgrounds.com", 200),
    ("Kongregate",      "https://www.kongregate.com/accounts/{u}", 200),
    ("GameJolt",        "https://gamejolt.com/@{u}", 200),
    ("Rumble",          "https://rumble.com/user/{u}", 200),
    ("Odysee",          "https://odysee.com/@{u}", 200),
    ("Minds",           "https://www.minds.com/{u}/", 200),
    ("Gab",             "https://gab.com/{u}", 200),
    ("Wellfound",       "https://wellfound.com/u/{u}", 200),
    ("Fiverr",          "https://www.fiverr.com/{u}", 200),
]

def _check_one(item, username):
    name, tpl, hit = item
    url = tpl.format(u=username)
    _, status, _, _ = core.http_get(url, timeout=8)
    if status in (0, 403, 429):
        return None
    if hit == 200:
        return (name, url) if status == 200 else None
    return (name, url) if status != 200 else None

def username_search(username, threads=16):
    """Kullanici adini ~87 platformda ara."""
    title(f"KULLANICI ADI OSINT: {username}")
    log("OSINT", f"username search: {username}")
    found, unclear = [], []
    with cf.ThreadPoolExecutor(max_workers=threads) as ex:
        futs = {ex.submit(_check_one, item, username): item for item in USER_PLATFORMS}
        for f in cf.as_completed(futs):
            res = f.result()
            if res is None:
                unclear.append(futs[f][0])
            elif res:
                found.append(res)
    found.sort()
    ok(f"{len(found)} platformda bulundu ({len(USER_PLATFORMS)} kontrol edildi):")
    for name, url in found:
        raw(f"   {C.G}{name:<18}{C.END} {url}")
    if unclear:
        warn(f"{len(unclear)} platform belirsiz (engellendi/zaman asimi): {', '.join(unclear)}")
    if not found:
        warn("Hicbir platformda bulunamadi (veya hepsi engellendi).")
    return found

# ============================================================
# E-POSTA OSINT
# ============================================================
def email_lookup(email):
    title(f"E-POSTA OSINT: {email}")
    email = email.strip().lower()
    if not core.is_valid_email(email):
        err(f"Gecersiz e-posta: {email}")
        return
    user, domain = email.split("@", 1)
    log("OSINT", f"email lookup: {email}")

    ok(f"Format: {user} @ {domain}")
    if domain.endswith(".edu.tr") or domain.endswith(".edu"):
        warn("Egitim alan adi (.edu) - ogrenci/personel hesabi olabilir.")

    mx = core.dns_resolve(domain, "MX")
    if mx:
        ok(f"MX kayitlari ({domain} e-posta aliyor):")
        for m in mx:
            raw(f"   {m['data']}")
    else:
        warn(f"{domain} icin MX kaydi bulunamadi - e-posta almiyor olabilir.")

    ip = core.resolve_host(domain)
    if ip:
        ok(f"Alan adi IP'si: {ip}")

    import hashlib
    h = hashlib.md5(email.encode()).hexdigest()
    gurl = f"https://www.gravatar.com/{h}?d=404"
    _, gs, _, _ = core.http_get(gurl, timeout=8)
    if gs == 200:
        ok(f"Gravatar hesabi VAR: https://www.gravatar.com/{h}")
        raw(f"   Profil: https://gravatar.com/{h}")
    else:
        info("Gravatar hesabi bulunamadi.")

    q = urllib.parse.quote('"' + email + '"')
    raw(f"   Google dork: \"{email}\"  ->  https://www.google.com/search?q={q}")
    q2 = urllib.parse.quote('"' + email + '" password')
    raw(f"   Breach arama: https://google.com/search?q={q2}")

    breach_lookup(email)

# ============================================================
# IFSA (BREACH) KONTROL
# ============================================================
def breach_lookup(email_or_username):
    """HIBP v3 API. Key: HIBP_API_KEY ortam degiskeni."""
    key = os.environ.get("HIBP_API_KEY")
    if not key:
        warn("HIBP_API_KEY tanimli degil - ifsa kontrolu atlandi. (HIBP_API_KEY=... ile dene)")
        return
    info("HaveIBeenPwned ifsa kontrolu...")
    headers = {"hibp-api-key": key}
    url = "https://haveibeenpwned.com/api/v3/breachedaccount/" + urllib.parse.quote(email_or_username)
    text, status, _, _ = core.http_get(url, timeout=15, headers=headers)
    if status == 200:
        try:
            breaches = json.loads(text)
            warn(f"{len(breaches)} ifsada bulundu:")
            for b in breaches:
                raw(f"   - {b.get('Name')} ({b.get('BreachDate')}) - {b.get('DataClasses', [])}")
            log("OSINT", f"HIBP: {len(breaches)} breach found for {email_or_username}")
        except Exception:
            warn("Ifsa verisi okunamadi.")
    elif status == 404:
        ok("Bilinen bir ifsada bulunamadi.")
    elif status == 401:
        err("HIBP API key gecersiz.")
    else:
        warn(f"HIBP yanit vermedi (HTTP {status}).")

def phone_lookup(phone):
    title(f"TELEFON OSINT: {phone}")
    phone = phone.strip().replace(" ", "").replace("-", "")
    if not core.is_valid_phone(phone):
        err("Gecersiz telefon numarasi.")
        return
    log("OSINT", f"phone lookup: {phone}")
    url = "https://api.veriphone.io/v2/verify?phone=" + urllib.parse.quote(phone)
    text, status, _, _ = core.http_get(url, timeout=12)
    if status == 200:
        try:
            j = json.loads(text)
        except Exception:
            j = None
        if j and j.get("phone_valid"):
            ok("Numara GECERLI.")
            raw(f"   Ulke: {j.get('country_name')} ({j.get('country_code')}, +{j.get('country_prefix')})")
            raw(f"   Operator: {j.get('carrier') or 'bilinmiyor'}")
            raw(f"   Hat tipi: {j.get('phone_type') or 'bilinmiyor'}")
            raw(f"   Uluslararasi: {j.get('international_formatted')}")
            raw(f"   Yerel: {j.get('local_format')}")
            if j.get("location"):
                raw(f"   Konum: {j.get('location')}")
        else:
            warn("Numara gecersiz veya ulasilamaz gorunuyor.")
    else:
        warn("Veriphone erisilemedi - yerel analiz:")
        digits = re.sub(r"\D", "", phone)
        raw(f"   Rakam sayisi: {len(digits)}")
        prefixes = {"+90": "Turkiye (TR)", "+1": "ABD/Kanada (NA)", "+44": "Birlesik Krallik (GB)",
                    "+49": "Almanya (DE)", "+33": "Fransa (FR)", "+31": "Hollanda (NL)",
                    "+971": "BAE (AE)", "+7": "Rusya/Kazakistan (RU)", "+34": "Ispanya (ES)",
                    "+39": "Italya (IT)", "+55": "Brezilya (BR)"}
        for p, cname in prefixes.items():
            if phone.startswith(p):
                raw(f"   Ulke: {cname}")
                break
        if digits.startswith("905") and len(digits) == 12:
            raw(f"   Operator on eki: 0{digits[2:5]} (Turkcell/Vodafone/Turk Telekom olabilir)")
    q = urllib.parse.quote('"' + phone + '"')
    raw(f"   Google dork: \"{phone}\" -> https://www.google.com/search?q={q}")

def ip_lookup(ip):
    title(f"IP OSINT: {ip}")
    if not core.is_valid_ip(ip):
        ip = core.resolve_host(ip)
        if not ip:
            err("Gecersiz IP/host.")
            return
        ok(f"Host cozuldu -> {ip}")
    log("OSINT", f"ip lookup: {ip}")
    for scheme in ("https", "http"):
        url = f"{scheme}://ip-api.com/json/{ip}?fields=status,country,countryCode,regionName,city,zip,lat,lon,timezone,isp,org,as,asname,reverse,mobile,proxy,hosting,query"
        text, status, _, _ = core.http_get(url, timeout=12)
        if status == 200 and text:
            try:
                j = json.loads(text)
            except Exception:
                j = None
            if j and j.get("status") == "success":
                ok("Bilgiler:")
                raw(f"   Ulke: {j.get('country')} ({j.get('countryCode')})")
                raw(f"   Bolge/Sehir: {j.get('regionName')} / {j.get('city')} ({j.get('zip')})")
                raw(f"   Koordinat: {j.get('lat')}, {j.get('lon')}")
                raw(f"   Saat dilimi: {j.get('timezone')}")
                raw(f"   ISP: {j.get('isp')}")
                raw(f"   Organizasyon: {j.get('org')}")
                raw(f"   AS: {j.get('as')}")
                if j.get("reverse"):
                    raw(f"   Reverse DNS: {j.get('reverse')}")
                flags = []
                if j.get("proxy"): flags.append("PROXY")
                if j.get("hosting"): flags.append("HOSTING/DC")
                if j.get("mobile"): flags.append("MOBIL")
                raw(f"   Ozellikler: {', '.join(flags) if flags else 'Ev/standart'}")
                log("OSINT", f"ip {ip}: {j.get('country')} {j.get('city')} {j.get('isp')}")
                return
            break
    err("ip-api.com erisilemedi.")

def domain_lookup(domain):
    title(f"ALAN ADI OSINT: {domain}")
    domain = domain.strip().lower()
    if not core.is_valid_domain(domain) and not core.is_valid_ip(domain):
        err("Gecersiz alan adi/IP.")
        return
    log("OSINT", f"domain lookup: {domain}")
    for rd in ("A", "AAAA", "MX", "NS", "TXT", "CNAME", "SOA"):
        recs = core.dns_resolve(domain, rd)
        if recs:
            ok(f"{rd} kayitlari:")
            seen = set()
            for r in recs:
                d = r["data"]
                if d in seen:
                    continue
                seen.add(d)
                raw(f"   {d}")
    ip = core.resolve_host(domain)
    if ip:
        raw(f"   -> IP: {ip}")
    whois(domain)

def whois(domain):
    """Minimal WHOIS sorgusu (port 43)."""
    import ssl as _ssl
    info("WHOIS sorgusu...")
    try:
        server = "whois.iana.org"
        resp = _whois_query(server, domain)
        ref = ""
        for line in resp.splitlines():
            if line.lower().startswith("refer:"):
                ref = line.split(":", 1)[1].strip()
                break
        if ref:
            ok(f"Ust seviye WHOIS sunucusu: {ref}")
            resp = _whois_query(ref, domain)
        lines = [l for l in resp.splitlines() if not l.startswith("%")]
        print("\n".join(lines)[:3500])
    except Exception as e:
        err(f"WHOIS basarisiz: {e}")

def _whois_query(server, query, port=43, timeout=15):
    import ssl as _ssl
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    s.connect((server, port))
    try:
        try:
            ctx = _ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = _ssl.CERT_NONE
            ss = ctx.wrap_socket(s, server_hostname=server)
            ss.sendall((query + "\r\n").encode())
        except Exception:
            s.sendall((query + "\r\n").encode())
            ss = s
        data = b""
        while True:
            chunk = ss.recv(4096)
            if not chunk:
                break
            data += chunk
            if len(data) > 100_000:
                break
        return data.decode("utf-8", errors="replace")
    finally:
        s.close()

def pwned_password(password):
    """K-anonimlik ile sifre ihlal kontrolu (PwnedPasswords API)."""
    import hashlib
    h = hashlib.sha1(password.encode()).hexdigest().upper()
    prefix, suffix = h[:5], h[5:]
    url = f"https://api.pwnedpasswords.com/range/{prefix}"
    text, status, _, _ = core.http_get(url, timeout=12)
    if status == 200 and text:
        for line in text.splitlines():
            s, count = line.split(":")
            if s.strip().upper() == suffix:
                warn(f"BU SIFRE {count.strip()} KEZ IHLAL EDILMIS VERILERDE GORUNDU!")
                log("OSINT", f"password pwned count={count.strip()}")
                return int(count)
        ok("Bu sifre bilinen hicbir ihlalde gorunmuyor.")
        return 0
    warn("pwnedpasswords API erisilemedi.")
    return -1

# ============================================================
# URL KISA URL AC (UNSHORTEN)
# ============================================================
def url_unshorten(url):
    """Kisa URL'nin son haline kadar tum yonlendirmeleri goster."""
    title("URL YONLENDIRME ANALIZI")
    url = url.strip()
    if not url:
        err("URL gerekli.")
        return None
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    log("OSINT", f"unshorten: {url}")
    hops = [url]

    class _Redirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            hops.append(newurl)
            return urllib.request.HTTPRedirectHandler.redirect_request(
                self, req, fp, code, msg, headers, newurl)

    opener = urllib.request.build_opener(_Redirect)
    req = urllib.request.Request(url, headers={"User-Agent": core.UA})
    status = 0
    final = url
    try:
        resp = opener.open(req, timeout=15)
        final = resp.geturl()
        status = resp.status
        resp.close()
    except urllib.error.HTTPError as e:
        final = e.geturl() if hasattr(e, "geturl") else url
        status = e.code
    except Exception as e:
        err(f"URL acilamadi: {e}")
        return None

    if len(hops) == 1:
        raw(f"   Yonlendirme yok. Direkt yanit: HTTP {status}")
    else:
        ok(f"{len(hops) - 1} yonlendirme bulundu:")
        for i, h in enumerate(hops):
            raw(f"   {i}. {C.C}{h}{C.END}")
    raw(f"   SON: {C.G}{final}{C.END}  (HTTP {status})")
    parsed = urllib.parse.urlparse(final)
    if parsed.query:
        raw(f"   Query parametreleri: {parsed.query[:200]}")
    host = parsed.netloc
    if host != urllib.parse.urlparse(url).netloc:
        ok(f"Farkli domaine gidiyor: {host}")
    log("OSINT", f"unshort result: {final}")
    return final
