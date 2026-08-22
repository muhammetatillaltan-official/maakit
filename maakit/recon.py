# -*- coding: utf-8 -*-
"""recon.py - subdomain kesfi, port tarama, web kesif, dizin fuzz, SSL/DNS/MAC."""
import concurrent.futures as cf
import json
import re
import socket
import ssl as _ssl

from . import core
from .core import C, err, info, log, ok, raw, title, warn

COMMON_SUBDOMAINS = """www mail ftp ssh dev test staging prod api app admin portal
vpn webmail ns1 ns2 mx smtp pop imap cpanel whm blog shop store support help
docs wiki git svn cdn static assets media img images video files download
cloud aws azure owa autodiscover autoconfig calendar drive office intranet
extranet hr job jobs careers news forums community members dashboard status
status2 health monitor metrics grafana kibana jenkins ci cd runner agent
uat qa sandbox demo beta alpha internal corp corporate intranet2 login sso
auth oauth id identity accounts billing payment pay gateway secure ssl
panel control cp2 server2 db database mysql postgres redis cache memcache
kibana elastic search solr api2 api3 services service ws websocket socket
irc chat voice phone sms gateway webhook hooks callback tracker pixel
analytics ads marketing email2 mail2 mx2 lists newsletter subscribe unsub
m p d m2 api4 loopback localhost test1 test2""".split()

COMMON_PATHS = """robots.txt sitemap.xml sitemap_index.xml .well-known/security.txt
admin login index.php index.html home about contact privacy terms
api docs swagger swagger-ui.html openapi.json v1 v2 v3 graphql
wp-admin wp-login.php wp-content wp-json xmlrpc.php administrator
admin.php config.php .git/config .env backup.sql database.sql dump.sql
phpinfo.php info.php server-status server-info status health healthz
console dashboard panel cpanel pma phpmyadmin myadmin dbadmin
uploads upload files images img css js assets static media
search q user users profile profiles account accounts settings
signup register signin logout forgot-password reset-password
cart checkout shop products product item items blog post posts
news contact-us about-us team careers jobs apply feedback report
error 404 500 test testing dev development staging old backup
archive temp tmp private secret hidden internal debug""".split()

def subdomain_enum(domain, threads=20, brute=True):
    """crt.sh sertifika kayitlari + kelime listesi ile alt alan adi kesfi."""
    title(f"SUBDOMAIN KESFI: {domain}")
    log("RECON", f"subdomain enum: {domain}")
    found = set()

    info("crt.sh sertifika sorgusu...")
    url = f"https://crt.sh/?q=%25.{domain}&output=json"
    text, status, _, _ = core.http_get(url, timeout=20)
    if status == 200 and text:
        try:
            j = json.loads(text)
            for row in j:
                name = row.get("name_value", "")
                for n in name.split("\n"):
                    n = n.strip().lstrip("*.").lower()
                    if n.endswith(domain) and n != domain:
                        found.add(n)
            ok(f"crt.sh: {len(found)} alt alan adi bulundu.")
        except Exception:
            warn("crt.sh JSON okunamadi.")
    else:
        warn(f"crt.sh yanit vermedi (HTTP {status}).")

    if brute:
        info(f"{len(COMMON_SUBDOMAINS)} kelime ile brute-force...")
        def _try(sub):
            host = f"{sub}.{domain}"
            ip = core.resolve_host(host)
            if ip:
                return (host, ip)
            return None
        with cf.ThreadPoolExecutor(max_workers=threads) as ex:
            futs = [ex.submit(_try, s) for s in COMMON_SUBDOMAINS]
            for f in cf.as_completed(futs):
                r = f.result()
                if r:
                    found.add(r[0])
        ok(f"Brute-force tamam. Toplam: {len(found)}")

    if not found:
        warn("Alt alan adi bulunamadi.")
        return []
    found = sorted(found)
    ok(f"Toplam {len(found)} alt alan adi:")
    for s in found:
        ip = core.resolve_host(s)
        raw(f"   {C.C}{s:<45}{C.END} {ip or ''}")
    return found

# ------------------------------------------------------------
# PORT TARAMA
# ------------------------------------------------------------
COMMON_PORTS = [21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143, 161, 443,
                445, 465, 587, 993, 995, 1433, 1521, 2049, 2375, 2376, 3000,
                3306, 3389, 4443, 5000, 5432, 5900, 5984, 6379, 7001, 8000,
                8008, 8080, 8081, 8088, 8443, 8888, 9000, 9090, 9200, 9300,
                10000, 11211, 27017, 50000]

PORT_HINTS = {21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
              80: "HTTP", 110: "POP3", 135: "RPC", 139: "NetBIOS", 143: "IMAP",
              161: "SNMP", 443: "HTTPS", 445: "SMB", 465: "SMTPS", 587: "SMTP",
              993: "IMAPS", 995: "POP3S", 1433: "MSSQL", 1521: "Oracle",
              2049: "NFS", 2375: "Docker", 3000: "Grafana/Dev", 3306: "MySQL",
              3389: "RDP", 5432: "PostgreSQL", 5900: "VNC", 5984: "CouchDB",
              6379: "Redis", 7001: "WebLogic", 8000: "HTTP-Alt", 8080: "HTTP-Alt",
              8081: "HTTP-Alt", 8443: "HTTPS-Alt", 8888: "HTTP-Alt", 9000: "App",
              9090: "Admin", 9200: "Elasticsearch", 9300: "ES-Transport",
              10000: "Webmin", 11211: "Memcached", 27017: "MongoDB", 50000: "SAP"}

def port_scan(host, ports=None, threads=100, timeout=1.0):
    """Hizli TCP connect tarayici."""
    title(f"PORT TARAMA: {host}")
    if not ports:
        ports = COMMON_PORTS
    ip = core.resolve_host(host)
    if not ip:
        err(f"Host cozulemedi: {host}")
        return []
    ok(f"Hedef IP: {ip}")
    log("RECON", f"port scan: {host} ({ip}) - {len(ports)} port")

    open_ports = []

    def _scan(port):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(timeout)
            if s.connect_ex((ip, port)) == 0:
                open_ports.append(port)
            s.close()
        except Exception:
            pass

    with cf.ThreadPoolExecutor(max_workers=threads) as ex:
        list(ex.map(_scan, ports))

    open_ports.sort()
    if not open_ports:
        warn("Acik port bulunamadi (firewall engelliyor olabilir).")
        return []
    ok(f"{len(open_ports)} acik port:")
    for p in open_ports:
        raw(f"   {C.G}{p:<6}{C.END} {PORT_HINTS.get(p, '')}")
    return open_ports

# ------------------------------------------------------------
# WEB KESIF
# ------------------------------------------------------------
SEC_HEADERS = {
    "Strict-Transport-Security": "HSTS eksik -> HTTPS zorlamasi yok",
    "Content-Security-Policy": "CSP eksik -> XSS riski artar",
    "X-Frame-Options": "XFO eksik -> Clickjacking riski",
    "X-Content-Type-Options": "MIME sniffing korumasi yok",
    "Referrer-Policy": "Referrer-Policy yok",
    "Permissions-Policy": "Permissions-Policy yok",
}

def web_recon(url):
    """HTTP header, guvenlik basliklari, teknoloji ve robots.txt analizi."""
    title(f"WEB KESIF: {url}")
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    log("RECON", f"web recon: {url}")

    text, status, final, hdrs = core.http_get(url, timeout=15, raw_resp=True)
    if status == 0:
        err("Siteye ulasilamadi.")
        return
    ok(f"Durum: HTTP {status}  (final: {final})")
    srv = hdrs.get("Server") or hdrs.get("server") or "-"
    raw(f"   Server: {srv}")
    for h in ("X-Powered-By", "x-powered-by"):
        if hdrs.get(h):
            raw(f"   X-Powered-By: {hdrs[h]}")
    for h in ("Set-Cookie", "set-cookie"):
        if hdrs.get(h):
            ck = hdrs[h]
            raw(f"   Cookie: {ck.split(';')[0]}...")
            if "HttpOnly" not in ck:
                warn("   Cookie HttpOnly degil!")
            if "Secure" not in ck:
                warn("   Cookie Secure bayragi yok!")
            if "SameSite" not in ck:
                warn("   Cookie SameSite yok (CSRF riski artar)")

    title("GUVENLIK BASLIKLARI")
    missing = 0
    for h, msg in SEC_HEADERS.items():
        if h in hdrs:
            ok(f"  {h}: MEVCUT")
        else:
            warn(f"  {msg}")
            missing += 1
    raw(f"   Eksik guvenlik basligi: {missing}")

    tech = []
    joined = (srv + " " + str(hdrs)).lower()
    techmap = {"nginx": "Nginx", "apache": "Apache", "cloudflare": "Cloudflare",
               "openresty": "OpenResty", "iis": "IIS", "caddy": "Caddy",
               "gunicorn": "Gunicorn", "uvicorn": "Uvicorn", "express": "Express.js",
               "django": "Django", "flask": "Flask", "laravel": "Laravel",
               "wordpress": "WordPress", "joomla": "Joomla", "drupal": "Drupal",
               "shopify": "Shopify", "magento": "Magento", "php": "PHP",
               "asp.net": "ASP.NET", "java": "Java", "node.js": "Node.js",
               "react": "React", "vue": "Vue.js", "angular": "Angular",
               "next.js": "Next.js", "nuxt": "Nuxt", "svelte": "Svelte"}
    for key, name in techmap.items():
        if key in joined:
            tech.append(name)
    if status == 200 and text:
        low = text[:200000].lower()
        for key, name in [("wp-content", "WordPress"), ("laravel", "Laravel"),
                          ("csrfmiddlewaretoken", "Django"), ("__next", "Next.js"),
                          ("nuxt", "Nuxt"), ("joomla", "Joomla")]:
            if key in low and name not in tech:
                tech.append(name)
        gen = re.search(r'<meta name="generator" content="([^"]+)"', text, re.I)
        if gen:
            tech.append(gen.group(1))
    if tech:
        ok(f"Teknoloji: {', '.join(dict.fromkeys(tech))}")
    else:
        warn("Teknoloji tespit edilemedi.")
    robots = core.http_get(final.rstrip("/") + "/robots.txt", timeout=10)
    if robots[1] == 200 and robots[0]:
        title("robots.txt")
        disallowed = [l for l in robots[0].splitlines() if l.lower().startswith("disallow")]
        for l in robots[0].splitlines()[:40]:
            raw(f"   {l}")
        if disallowed:
            warn(f"{len(disallowed)} dizin engellenmis - kesif hedefi olabilir!")
    else:
        warn("robots.txt yok veya erisilemedi.")
    return final

def dir_fuzz(url, wordlist=None, threads=15):
    """Ortak dizin/dosya kontrolu (status: 200/301/302/403)."""
    title(f"DIZIN FUZZ: {url}")
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    url = url.rstrip("/")
    if not wordlist:
        wordlist = COMMON_PATHS
    log("RECON", f"dir fuzz: {url} - {len(wordlist)} kelime")
    hits = []

    def _check(path):
        target = f"{url}/{path}"
        _, status, _, _ = core.http_get(target, timeout=6)
        return (target, status) if status in (200, 301, 302, 403, 500) else None

    with cf.ThreadPoolExecutor(max_workers=threads) as ex:
        futs = [ex.submit(_check, p) for p in wordlist]
        for f in cf.as_completed(futs):
            r = f.result()
            if r:
                hits.append(r)
    hits.sort(key=lambda x: x[1])
    if not hits:
        warn("Ilginc dizin bulunamadi.")
        return []
    ok(f"{len(hits)} ilginc yol:")
    for target, status in hits:
        color = C.G if status == 200 else (C.Y if status in (301, 302) else C.D)
        raw(f"   {color}[{status}]{C.END} {target}")
    return hits

# ------------------------------------------------------------
# SSL/TLS BILGISI
# ------------------------------------------------------------
def ssl_info(host, port=443):
    """SSL/TLS sertifika ve el sikismasi bilgisi."""
    title(f"SSL/TLS BILGISI: {host}:{port}")
    log("RECON", f"ssl info: {host}:{port}")
    ctx = _ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = _ssl.CERT_NONE
    try:
        with socket.create_connection((host, port), timeout=10) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ss:
                der = ss.getpeercert(binary_form=True)
                info(f"TLS surum: {ss.version()}")
                info(f"Sifreleme: {ss.cipher()}")
                try:
                    cert = _ssl._ssl._test_decode_cert(der)
                except Exception:
                    cert = None
                if not cert:
                    try:
                        pem = _ssl.DER_cert_to_PEM_cert(der)
                        cert = {"pem": pem}
                    except Exception:
                        cert = {"pem": "-"}
                ok("Sertifika:")
                subj = cert.get("subject", ())
                if subj:
                    cn = [v for k, v in subj if k == "commonName"]
                    if cn:
                        raw(f"   CN: {cn[0]}")
                raw(f"   Veren (issuer): {_fmt_issuer(cert.get('issuer', ()))}")
                if cert.get("notBefore"):
                    raw(f"   Gecerlilik baslangici: {cert.get('notBefore')}")
                if cert.get("notAfter"):
                    raw(f"   Gecerlilik sonu: {cert.get('notAfter')}")
                if cert.get("serialNumber"):
                    raw(f"   Seri no: {cert.get('serialNumber')}")
                if cert.get("subjectAltName"):
                    san = [f"{t}:{v}" for t, v in cert.get("subjectAltName")]
                    raw(f"   SAN: {', '.join(san[:20])}")
                if "pem" in cert and cert.get("pem") != "-":
                    raw(f"   PEM: {cert['pem'][:120].replace(chr(10), ' ')}...")
    except Exception as e:
        err(f"SSL/TLS baglanti basarisiz: {e}")

def _fmt_issuer(issuer):
    if not issuer:
        return "-"
    parts = [f"{k}={v}" for k, v in issuer]
    return ", ".join(parts[:8]) if parts else "-"

# ------------------------------------------------------------
# DNS SORGU
# ------------------------------------------------------------
def dns_query(name, rdtype="A"):
    """DNS-over-HTTPS ile kayit sorgusu."""
    title(f"DNS SORGU: {name} ({rdtype})")
    rdtype = rdtype.upper()
    recs = core.dns_resolve(name, rdtype)
    if not recs:
        warn(f"{rdtype} kaydi bulunamadi (veya DNS yanit vermedi).")
        return []
    ok(f"{len(recs)} kayit:")
    seen = set()
    for r in recs:
        d = r["data"]
        if d in seen:
            continue
        seen.add(d)
        raw(f"   {C.C}{r['type']:<6}{C.END} {d}")
    log("RECON", f"dns {name} {rdtype}: {len(recs)} kayit")
    return recs

# ------------------------------------------------------------
# MAC VENDOR
# ------------------------------------------------------------
def mac_vendor(mac):
    """MAC adresi uretici (OUI) sorgusu."""
    title(f"MAC VENDOR: {mac}")
    mac = mac.strip().lower().replace(":", "").replace("-", "").replace(".", "")
    if len(mac) < 6 or not re.match(r"^[0-9a-f]+$", mac):
        err("Gecersiz MAC adresi (6+ hex karakter gerekli).")
        return None
    oui = mac[:6].upper()
    log("RECON", f"mac vendor: {oui}")
    # 1. maclookup.app (JSON, ucretsiz)
    url = f"https://api.maclookup.app/v2/macs/{oui}"
    text, status, _, _ = core.http_get(url, timeout=12,
                                       headers={"Accept": "application/json"})
    if status == 200 and text:
        try:
            j = json.loads(text)
        except Exception:
            j = None
        if j and j.get("success"):
            ok(f"Uretici: {j.get('company') or j.get('name') or 'bilinmiyor'}")
            raw(f"   Adres: {j.get('address') or '-'}")
            raw(f"   Ulke: {j.get('country') or '-'}")
            raw(f"   Baslangic: {j.get('start_hex')}  Bitis: {j.get('end_hex')}")
            raw(f"   Blok tipi: {j.get('block_type') or '-'}")
            return j.get("company")
    # 2. macvendors.com (duz metin)
    url2 = f"https://api.macvendors.com/{oui}"
    text2, status2, _, _ = core.http_get(url2, timeout=12)
    if status2 == 200 and text2 and len(text2) < 200:
        ok(f"Uretici: {text2.strip()}")
        return text2.strip()
    warn("MAC vendor servisleri yanit vermedi.")
    return None

# ------------------------------------------------------------
# HTTP HEADER GOSTER
# ------------------------------------------------------------
def http_headers(url):
    """Bir URL'nin tum HTTP yanit basliklarini goster."""
    title(f"HTTP BASLIKLARI: {url}")
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    text, status, final, hdrs = core.http_get(url, timeout=15, raw_resp=True)
    if status == 0:
        err("Siteye ulasilamadi.")
        return
    ok(f"HTTP {status}  ({final})")
    for k in sorted(hdrs):
        raw(f"   {C.C}{k:<28}{C.END} {hdrs[k][:180]}")
    log("RECON", f"headers {url}: {status}")
    return hdrs
