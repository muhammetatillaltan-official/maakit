# -*- coding: utf-8 -*-
"""core.py - renk, HTTP, cikti ve rapor yardimcilari (sifir bagimlilik)."""
import json
import os
import platform
import re
import socket
import ssl
import sys
import urllib.parse
import urllib.request
from datetime import datetime

# ---------------- Renkler ----------------
if platform.system() == "Windows":
    os.system("")
_ESC = "\x1b["

class C:
    R = _ESC + "91m"; G = _ESC + "92m"; Y = _ESC + "93m"
    B = _ESC + "94m"; M = _ESC + "95m"; C = _ESC + "96m"
    W = _ESC + "97m"; D = _ESC + "90m"; BOLD = _ESC + "1m"
    END = _ESC + "0m"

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

def banner(text, width=56, color=C.M):
    pad = max(0, width - len(text) - 4)
    print(color + "=" * width + C.END)
    print(color + "| " + C.BOLD + text + " " * pad + "|" + C.END)
    print(color + "=" * width + C.END)

def title(text):
    print()
    print(C.BOLD + C.C + "== " + _d(text) + " ==" + C.END)

# ---------------- HTTP ----------------
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

def http_get(url, timeout=12, headers=None, redirects=True, raw_resp=False):
    """Basit GET istegi. (data, status, final_url, resp_headers) dondurur."""
    h = {"User-Agent": UA, "Accept-Language": "tr-TR,tr;q=0.9,en;q=0.8"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    data = b""
    status = 0
    final_url = url
    rheaders = {}
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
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

def log(kind, text):
    _report.append(f"[{kind.upper()}] {text}")

def save_report(path=None):
    if path is None:
        path = f"maakit_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write("Maakit Rapor - " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "\n")
            f.write("=" * 60 + "\n")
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
def http_request(method, url, timeout=12, headers=None, data=None, raw_resp=False):
    """Genel HTTP istegi (GET/POST/PUT/DELETE). (text, status, final_url, rheaders) dondurur."""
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
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    data_b = b""
    status = 0
    final_url = url
    rheaders = {}
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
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
def prompt(msg, secret=False):
    """Renkli girdi istemi. EOF/CTRL-C'de None doner."""
    try:
        if secret:
            import getpass
            return getpass.getpass(f"{C.Y}{msg}{C.END} ").strip()
        return input(f"{C.Y}{msg}{C.END} ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return None
