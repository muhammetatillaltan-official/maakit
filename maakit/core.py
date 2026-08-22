# -*- coding: utf-8 -*-
"""core.py - renk, HTTP, konfigurasyon, cikti ve rapor yardimcilari (sifir bagimlilik)."""
import json
import os
import platform
import re
import socket
import ssl
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime

# ---------------- Renkler ----------------
if platform.system() == "Windows":
    os.system("")
_ESC = "\x1b["

class C:
    R = _ESC + "91m"; G = _ESC + "92m"; Y = _ESC + "93m"
    B = _ESC + "94m"; M = _ESC + "95m"; CY = _ESC + "96m"
    C = CY  # eski modullerdeki C.C kullanimi icin alias
    W = _ESC + "97m"; D = _ESC + "90m"; BOLD = _ESC + "1m"
    U = _ESC + "4m"; REV = _ESC + "7m"; END = _ESC + "0m"
    # 256 renk: kirmizi ates gradyan palette
    R1 = _ESC + "38;5;196m"  # parlak kirmizi
    R2 = _ESC + "38;5;202m"  # kirmizi-turuncu
    R3 = _ESC + "38;5;208m"  # turuncu
    R4 = _ESC + "38;5;214m"  # turuncu-sari
    R5 = _ESC + "38;5;220m"  # sari

FIRE = [C.R1, C.R2, C.R3, C.R4, C.R5]

# Windows konsolunda Unicode/box-drawing karakterler icin UTF-8 cikti
if platform.system() == "Windows":
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

def _d(s):
    try:
        return str(s)
    except Exception:
        return repr(s)

def info(msg):
    print(f"{C.B}[*]{C.END} {_d(msg)}")

def ok(msg):
    print(f"{C.G}[+]{C.END} {_d(msg)}")

def warn(msg):
    print(f"{C.Y}[!]{C.END} {_d(msg)}")

def err(msg):
    print(f"{C.R}[-]{C.END} {_d(msg)}")

def raw(msg=""):
    print(_d(msg))

def banner(text, width=56, color=C.R):
    pad = max(0, width - len(text) - 4)
    print(color + "=" * width + C.END)
    print(color + "| " + C.BOLD + text + " " * pad + "|" + C.END)
    print(color + "=" * width + C.END)

def title(text):
    print()
    print(C.BOLD + C.CY + "== " + _d(text) + " ==" + C.END)

def gradient(text, colors=None):
    """Metni renk gradyaniyla yazdir (her satir icin renk degisir)."""
    if colors is None:
        colors = FIRE
    lines = text.splitlines()
    out = []
    n = len(colors)
    for i, ln in enumerate(lines):
        out.append(colors[i % n] + ln + C.END)
    return "\n".join(out)

def hr(char="─", width=58, color=C.D):
    return color + char * width + C.END

# ---------------- Konfigurasyon ----------------
CONFIG = {
    "timeout": 12,       # HTTP zaman asimi (saniye)
    "threads": 16,       # varsayilan paralel is parcasi
    "delay": 0.0,        # islemler arasi bekleme (saniye)
    "proxy": None,       # ornek: http://127.0.0.1:8080
    "output": "text",    # text | json
    "verbose": False,    # ayrintili cikti
}

_CONFIG_LOCK = threading.Lock()
_CONFIG_FILE = os.path.join(os.path.expanduser("~"), ".maakit_config.json")

def _load_config():
    """Kayitli teknik ayarlari dosyadan yukle (yoksa varsayilanlar)."""
    try:
        if os.path.exists(_CONFIG_FILE):
            with open(_CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            for k, v in data.items():
                if k in CONFIG:
                    try:
                        CONFIG[k] = set_cfg_value(k, v)
                    except Exception:
                        pass
    except Exception:
        pass

def set_cfg_value(k, v):
    """Tek bir ayari dogrula ve yeni degeri don. Hata durumunda raise eder."""
    if k == "timeout":
        nv = int(v)
        if not 1 <= nv <= 300:
            raise ValueError("timeout 1-300 arasi olmali")
        return nv
    if k == "threads":
        nv = int(v)
        if not 1 <= nv <= 512:
            raise ValueError("threads 1-512 arasi olmali")
        return nv
    if k == "delay":
        nv = float(v)
        if nv < 0 or nv > 3600:
            raise ValueError("delay 0-3600 arasi olmali")
        return nv
    if k == "proxy":
        return (v.strip() or None) if isinstance(v, str) else v
    if k == "output":
        nv = (v or "text").strip().lower()
        if nv not in ("text", "json"):
            raise ValueError("output 'text' veya 'json' olmali")
        return nv
    if k == "verbose":
        return str(v).strip().lower() in ("1", "true", "yes", "evet", "on")
    raise KeyError(k)

def _save_config():
    """Mevcut ayarlari dosyaya yaz."""
    try:
        with open(_CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(CONFIG, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

_load_config()

def get_cfg(key=None):
    with _CONFIG_LOCK:
        if key is None:
            return dict(CONFIG)
        return CONFIG.get(key)

def set_cfg(key, value):
    """Konfigurasyon degeri ayarla (dogrulamali + dosyaya kaydeder)."""
    with _CONFIG_LOCK:
        k = key.lower()
        if k not in CONFIG:
            return False
        CONFIG[k] = set_cfg_value(k, value)
        _save_config()
        return True

def show_cfg():
    """Aktif teknik ayarlari goster."""
    title("TEKNIK AYARLAR")
    labels = {
        "timeout": "HTTP zaman asimi",
        "threads": "Paralel is parcasi",
        "delay": "Istek arasi gecikme",
        "proxy": "Proxy (HTTP)",
        "output": "Cikti formati",
        "verbose": "Ayrintili mod",
    }
    for k, v in CONFIG.items():
        col = C.G if v not in (None, False, "text") else C.W
        raw(f"   {C.C}{k:<10}{C.END} {col}{v!r:<12}{C.END} {labels.get(k, '')}")

# ---------------- HTTP ----------------
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

def _opener(timeout):
    """Proxy + SSL destekli url opener olustur (CONFIG['proxy'] kullanir)."""
    handlers = []
    proxy = get_cfg("proxy")
    if proxy:
        try:
            handlers.append(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
        except Exception:
            pass
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    handlers.append(urllib.request.HTTPSHandler(context=ctx))
    return urllib.request.build_opener(*handlers)

def http_get(url, timeout=None, headers=None, redirects=True, raw_resp=False):
    """Basit GET istegi. (data, status, final_url, resp_headers) dondurur."""
    if timeout is None:
        timeout = get_cfg("timeout")
    h = {"User-Agent": UA, "Accept-Language": "tr-TR,tr;q=0.9,en;q=0.8"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    data = b""
    status = 0
    final_url = url
    rheaders = {}
    opener = _opener(timeout)
    try:
        with opener.open(req, timeout=timeout) as r:
            data = r.read()
            status = r.status
            final_url = r.geturl()
            rheaders = dict(r.headers.items())
    except urllib.error.HTTPError as e:
        status = e.code
        try:
            data = e.read()
        except Exception:
            data = b""
        rheaders = dict(e.headers.items())
    except Exception as e:
        if raw_resp:
            return None, None, None, None
        return None, 0, url, {}
    try:
        text = data.decode("utf-8", errors="replace")
    except Exception:
        text = ""
    if raw_resp:
        return (text, status, final_url, rheaders)
    return text, status, final_url, rheaders

def dns_resolve(name, rdtype="A"):
    """DNS-over-HTTPS (dns.google) ile kayit sorgusu. Stdlib, key yok."""
    if rdtype not in ("A", "AAAA", "MX", "NS", "TXT", "CNAME", "SOA"):
        rdtype = "A"
    url = ("https://dns.google/resolve?name=" + urllib.parse.quote(name)
           + "&type=" + rdtype)
    text, status, _, _ = http_get(url, timeout=10)
    if status != 200 or not text:
        return []
    try:
        j = json.loads(text)
    except Exception:
        return []
    out = []
    for a in j.get("Answer", []):
        if a.get("type") and a.get("data"):
            out.append({"type": a["type"], "data": a["data"]})
    return out

def resolve_host(name):
    """sistem DNS ile IP bul"""
    try:
        return socket.gethostbyname(name)
    except Exception:
        return None

def is_valid_ip(s):
    try:
        socket.inet_aton(s)
        return True
    except Exception:
        return False

def is_valid_domain(s):
    return bool(re.match(r"^(?=.{1,253}$)(?!-)[A-Za-z0-9-]{1,63}(?<!-)\.(?:[A-Za-z]{2,63})$", s))

def is_valid_email(s):
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$", s))

def is_valid_phone(s):
    digits = re.sub(r"[^\d+]", "", s)
    return 7 <= len(re.sub(r"\D", "", digits)) <= 15

# ---------------- Rapor ----------------
_report = []
_report_lock = threading.Lock()

def log(kind, text):
    with _report_lock:
        _report.append(f"[{kind.upper()}] {text}")

def save_report(path=None):
    if path is None:
        path = f"maakit_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write("Maakit Rapor - " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "\n")
            f.write("=" * 60 + "\n")
            with _report_lock:
                for line in _report:
                    f.write(line + "\n")
            f.write("=" * 60 + "\n")
        ok(f"Rapor kaydedildi: {path}")
        return path
    except Exception as e:
        err(f"Rapor yazilamadi: {e}")
        return None

def json_out(obj, path=None):
    if path is None:
        path = f"maakit_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2, default=str)
        ok(f"JSON kaydedildi: {path}")
        return path
    except Exception as e:
        err(f"JSON yazilamadi: {e}")
        return None

# ---------------- Genel istek (method + data destekli) ----------------
def http_request(method, url, timeout=None, headers=None, data=None, raw_resp=False):
    """Genel HTTP istegi (GET/POST/PUT/DELETE). (text, status, final_url, rheaders) dondurur."""
    if timeout is None:
        timeout = get_cfg("timeout")
    h = {"User-Agent": UA, "Accept-Language": "tr-TR,tr;q=0.9,en;q=0.8"}
    if headers:
        h.update(headers)
    body = None
    if data is not None:
        if isinstance(data, (dict, list)):
            body = json.dumps(data).encode("utf-8")
            h.setdefault("Content-Type", "application/json")
        elif isinstance(data, str):
            body = data.encode("utf-8")
        else:
            body = data
    req = urllib.request.Request(url, data=body, headers=h, method=method.upper())
    data_b = b""
    status = 0
    final_url = url
    rheaders = {}
    opener = _opener(timeout)
    try:
        with opener.open(req, timeout=timeout) as r:
            data_b = r.read()
            status = r.status
            final_url = r.geturl()
            rheaders = dict(r.headers.items())
    except urllib.error.HTTPError as e:
        status = e.code
        try:
            data_b = e.read()
        except Exception:
            data_b = b""
        rheaders = dict(e.headers.items())
    except Exception:
        if raw_resp:
            return None, None, None, None
        return None, 0, url, {}
    try:
        text = data_b.decode("utf-8", errors="replace")
    except Exception:
        text = ""
    if raw_resp:
        return (text, status, final_url, rheaders)
    return text, status, final_url, rheaders

# ---------------- Girdi ----------------
def prompt(msg, secret=False, default=None):
    """Renkli girdi istemi. EOF/CTRL-C'de None doner."""
    suf = f" [{default}]" if default is not None else ""
    try:
        if secret:
            import getpass
            v = getpass.getpass(f"{C.Y}{msg}{suf}{C.END} ").strip()
        else:
            v = input(f"{C.Y}{msg}{suf}{C.END} ").strip()
        if not v and default is not None:
            return default
        return v
    except (EOFError, KeyboardInterrupt):
        print()
        return None

# ---------------- Yardimci: ilerleme sayaci ----------------
class Counter:
    """Is parcasi sayaci: total/ok/hit + canli gorunum."""
    def __init__(self, total=0, label=""):
        self.total = total
        self.label = label
        self.done = 0
        self.hits = 0
        self._lock = threading.Lock()
        self._start = time.time()

    def tick(self, hit=False):
        with self._lock:
            self.done += 1
            if hit:
                self.hits += 1

    def elapsed(self):
        return time.time() - self._start

    def summary(self):
        return (f"{self.label} ilerleme: {self.done}/{self.total} "
                f"(bulunan: {self.hits}) suresi: {self.elapsed():.1f}s")
