# -*- coding: utf-8 -*-
"""tools.py - hash tanimlama, sifre/wordlist uretici, decoder'lar."""
import base64
import hashlib
import html
import json
import random
import re
import secrets
import string
import urllib.parse

from . import core
from .core import C, err, info, log, ok, raw, title, warn

# ------------------------------------------------------------
# HASH TANIMLAMA
# ------------------------------------------------------------
def hash_identify(h):
    """Regex ile hash tipi tespiti."""
    title("HASH TANIMLAMA")
    h = h.strip()
    log("TOOLS", f"hash id: {h[:32]}")
    if not re.match(r"^[a-fA-F0-9$.:/!*_=+,-]+$", h):
        warn("Alfabetik olmayan karakterler - hashed olmayabilir (base64?).")
    length = len(h)
    lo = h.lower()
    results = []
    if re.match(r"^[0-9a-f]{32}$", lo): results.append("MD5")
    if re.match(r"^[0-9a-f]{40}$", lo): results.append("SHA-1")
    if re.match(r"^[0-9a-f]{56}$", lo): results.append("SHA-224")
    if re.match(r"^[0-9a-f]{64}$", lo): results.append("SHA-256")
    if re.match(r"^[0-9a-f]{96}$", lo): results.append("SHA-384")
    if re.match(r"^[0-9a-f]{128}$", lo): results.append("SHA-512")
    if lo.startswith("$2a$") or lo.startswith("$2b$") or lo.startswith("$2y$"): results.append("bcrypt")
    if lo.startswith("$1$"): results.append("MD5-crypt")
    if lo.startswith("$5$"): results.append("SHA-256-crypt")
    if lo.startswith("$6$"): results.append("SHA-512-crypt")
    if lo.startswith("$apr1$"): results.append("Apache MD5")
    if re.match(r"^[0-9a-f]{32}:[0-9a-f]+$", lo): results.append("MD5:salt (phpass tarzi)")
    if re.match(r"^[0-9]{1,10}:[a-f0-9]{40}:[a-f0-9]{32}$", lo): results.append("Drupal7")
    if re.match(r"^sha1\$[0-9a-f]{40}\$[0-9a-f]{16}$", lo): results.append("Django SHA1")
    if re.match(r"^pbkdf2_sha256\$", lo): results.append("Django PBKDF2")
    if re.match(r"^\$P\$|^\$H\$", lo): results.append("phpass (WordPress)")
    if re.match(r"^[0-9a-f]{16}$", lo): results.append("MD5(16) / MySQL")
    if re.match(r"^[0-9a-f]{8}$", lo): results.append("CRC32? / Unix crypt kisa")
    if re.match(r"^[0-9a-f]{40}:[0-9a-f]+$", lo): results.append("SHA1:salt")
    if re.match(r"^[a-zA-Z0-9+/]{16,}={0,2}$", h): results.append("Base64 (32-64 byte)")
    if not results:
        results.append("Bilinmiyor - uzunluk " + str(length))
    for r in results:
        ok(f"Muhtemel: {r}")
    raw(f"   Uzunluk: {length} karakter")
    return results

# ------------------------------------------------------------
# HASH LOOKUP (crc32 + common)
# ------------------------------------------------------------
def hash_lookup(h):
    """Cevrimici cozum denemesi (public servisler)."""
    title("HASH LOOKUP")
    h = h.strip()
    if len(h) != 32 or not re.match(r"^[0-9a-f]{32}$", h.lower()):
        warn("Lookup yalnizca 32-karakter MD5 icin denenir.")
        return None
    try:
        url = f"https://api.hashify.net/hash/md5/hex/{h}"
        text, status, _, _ = core.http_get(url, timeout=12)
        if status == 200 and text:
            j = json.loads(text)
            if j.get("Digest"):
                raw(f"   Hashify: {j['Digest'][:80]}")
    except Exception:
        pass
    url2 = f"https://www.md5online.org/md5-decrypt.html"
    info(f"Manuel deneme: {url2} (hash'i yapistir)")
    return None

# ------------------------------------------------------------
# DECODER'LAR
# ------------------------------------------------------------
def decode_all(s):
    """Base64, URL, hex, html entity dene."""
    title("DECODE")
    s = s.strip()
    log("TOOLS", "decode attempt")
    try:
        b = base64.b64decode(s + "=" * (-len(s) % 4))
        ok(f"Base64: {b.decode('utf-8', errors='replace')}")
    except Exception:
        warn("Base64 olarak cozulemedi.")
    try:
        ok(f"URL: {urllib.parse.unquote(s)}")
    except Exception:
        pass
    if re.match(r"^[0-9a-fA-F\s]+$", s) and len(s) % 2 == 0:
        try:
            ok(f"HEX: {bytes.fromhex(s).decode('utf-8', errors='replace')}")
        except Exception:
            pass
    try:
        ok(f"HTML: {html.unescape(s)}")
    except Exception:
        pass

# ------------------------------------------------------------
# SIFRE URETICI
# ------------------------------------------------------------
def password_gen(length=16, upper=True, digits=True, symbols=True):
    """Guclu rastgele sifre uret."""
    title(f"SIFRE URETICI ({length} karakter)")
    if length < 8:
        length = 8
        warn("Minimum 8 karaktere yukseltildi.")
    pool = string.ascii_lowercase
    if upper: pool += string.ascii_uppercase
    if digits: pool += string.digits
    if symbols: pool += "!@#$%^&*()-_=+[]{};:,.<>?"
    if not pool:
        pool = string.ascii_letters + string.digits
    pwd = "".join(secrets.choice(pool) for _ in range(length))
    ok(f"Uretilen sifre: {C.G}{pwd}{C.END}")
    entropy = len(pool)
    raw(f"   Karakter seti: {entropy} sembol -> ~{length * (entropy.bit_length() - 1)} bit entropi")
    raw(f"   Sifreyi kaydetmeden once pwned kontrolu yap: maakit pwned \"{pwd[:8]}...\"")
    return pwd

# ------------------------------------------------------------
# WORDLIST URETICI
# ------------------------------------------------------------
def wordlist_gen(keywords, years=None, out="wordlist.txt", leet=True):
    """Anahtar kelimelerden kişiselleştirilmiş wordlist uret."""
    title("WORDLIST URETICI")
    if isinstance(keywords, str):
        keywords = [k.strip() for k in keywords.split(",") if k.strip()]
    if not keywords:
        err("En az bir anahtar kelime gerekli.")
        return
    if years is None:
        years = [str(y) for y in range(1990, 2027)]
    words = set()
    specials = ["", "!", "@", "#", "$", "%", "123", "1234", "12345", "1", "42", "7"]
    leet_map = {"a": "4", "e": "3", "i": "1", "o": "0", "s": "5", "t": "7"}

    def _leet(w):
        return "".join(leet_map.get(c, c) for c in w)

    base = list(keywords)
    for k in keywords:
        base.append(k.capitalize())
        base.append(k.upper())
        if leet:
            base.append(_leet(k))
            base.append(_leet(k).capitalize())
    base = list(dict.fromkeys(base))
    for w in base:
        for s in specials:
            words.add(w + s)
            words.add(w.capitalize() + s)
            words.add(w.upper() + s)
            if s:
                words.add(s + w)
    for y in years:
        for w in keywords:
            words.add(w + y)
            words.add(w.capitalize() + y)
            words.add(y + w)
    for i in range(len(keywords)):
        for j in range(len(keywords)):
            if i != j:
                words.add(keywords[i] + keywords[j])
                words.add(keywords[i].capitalize() + keywords[j].capitalize())
    words = sorted(words)
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(words) + "\n")
    ok(f"{len(words)} kelime uretildi -> {out}")
    raw(f"   Ornekler: {', '.join(list(words)[:8])}")
    return list(words)
