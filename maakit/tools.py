# -*- coding: utf-8 -*-
"""tools.py - hash tanimlama/lookup, sifre uretici/analiz, wordlist, decoder, metin hash."""
import base64
import binascii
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
    if re.match(r"^[0-9a-f]{16}$", lo): results.append("MD5(16) / MySQL")
    if re.match(r"^[0-9a-f]{8}$", lo): results.append("CRC32? / Unix crypt kisa")
    if re.match(r"^[0-9a-f]{40}:[0-9a-f]+$", lo): results.append("SHA1:salt")
    if re.match(r"^[0-9a-f]{32}:[0-9a-f]+$", lo): results.append("MD5:salt (phpass tarzi)")
    if re.match(r"^[0-9]{1,10}:[a-f0-9]{40}:[a-f0-9]{32}$", lo): results.append("Drupal7")
    if re.match(r"^sha1\$[0-9a-f]{40}\$[0-9a-f]{16}$", lo): results.append("Django SHA1")
    if re.match(r"^pbkdf2_sha256\$", lo): results.append("Django PBKDF2")
    if re.match(r"^\$P\$|^\$H\$", lo): results.append("phpass (WordPress)")
    if lo.startswith("$2a$") or lo.startswith("$2b$") or lo.startswith("$2y$"): results.append("bcrypt")
    if lo.startswith("$1$"): results.append("MD5-crypt")
    if lo.startswith("$5$"): results.append("SHA-256-crypt")
    if lo.startswith("$6$"): results.append("SHA-512-crypt")
    if lo.startswith("$apr1$"): results.append("Apache MD5")
    if re.match(r"^[a-zA-Z0-9+/]{16,}={0,2}$", h): results.append("Base64 (32-64 byte)")
    if not results:
        results.append("Bilinmiyor - uzunluk " + str(length))
    for r in results:
        ok(f"Muhtemel: {r}")
    raw(f"   Uzunluk: {length} karakter")
    return results

# ------------------------------------------------------------
# HASH LOOKUP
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
    url2 = "https://www.md5online.org/md5-decrypt.html"
    info(f"Manuel deneme: {url2} (hash'i yapistir)")
    return None

# ------------------------------------------------------------
# DECODER'LAR (genisletilmis)
# ------------------------------------------------------------
def decode_all(s):
    """Base64/URL/hex/html/rot13/base32/base58/binary cozum dene."""
    title("DECODE")
    s = s.strip()
    log("TOOLS", "decode attempt")
    try:
        b = base64.b64decode(s + "=" * (-len(s) % 4))
        ok(f"Base64: {b.decode('utf-8', errors='replace')}")
    except Exception:
        warn("Base64 olarak cozulemedi.")
    try:
        b = base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))
        ok(f"Base64URL: {b.decode('utf-8', errors='replace')}")
    except Exception:
        pass
    try:
        ok(f"URL: {urllib.parse.unquote(s)}")
    except Exception:
        pass
    if re.match(r"^[0-9a-fA-F\s]+$", s) and len(s.replace(" ", "")) % 2 == 0:
        try:
            ok(f"HEX: {bytes.fromhex(s).decode('utf-8', errors='replace')}")
        except Exception:
            pass
    try:
        ok(f"HTML: {html.unescape(s)}")
    except Exception:
        pass
    try:
        r13 = s.translate(str.maketrans(
            "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
            "NOPQRSTUVWXYZABCDEFGHIJKLMnopqrstuvwxyzabcdefghijklm"))
        ok(f"ROT13: {r13}")
    except Exception:
        pass
    try:
        b = base64.b32decode(s.replace(" ", "").upper() + "=" * (-len(s) % 8))
        ok(f"Base32: {b.decode('utf-8', errors='replace')}")
    except Exception:
        warn("Base32 olarak cozulemedi.")
    try:
        b58 = _b58decode(s)
        ok(f"Base58: {b58.decode('utf-8', errors='replace')}")
    except Exception:
        pass
    if re.match(r"^[01\s]+$", s):
        try:
            bits = s.replace(" ", "")
            b = int(bits, 2).to_bytes((len(bits) + 7) // 8, "big")
            ok(f"BINARY: {b.decode('utf-8', errors='replace')}")
        except Exception:
            pass

_B58_ALPHA = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"

def _b58decode(s):
    n = 0
    for c in s.strip():
        n = n * 58 + _B58_ALPHA.index(c)
    pad = 0
    for c in s.strip():
        if c == "1":
            pad += 1
        else:
            break
    return b"\x00" * pad + n.to_bytes((n.bit_length() + 7) // 8, "big") if n else b""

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
    """Anahtar kelimelerden kisisellestirilmis wordlist uret."""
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

# ------------------------------------------------------------
# SIFRE GUC ANALIZI (0-100)
# ------------------------------------------------------------
_WEAK_PASSWORDS = {
    "123456", "password", "12345678", "qwerty", "123456789", "12345",
    "1234", "111111", "1234567", "dragon", "123123", "baseball",
    "abc123", "football", "monkey", "letmein", "696969", "shadow",
    "master", "666666", "qwertyuiop", "123321", "mustang", "1234567890",
    "michael", "654321", "superman", "1qaz2wsx", "7777777", "121212",
    "000000", "qazwsx", "123qwe", "killer", "trustno1", "jordan",
    "jennifer", "zxcvbnm", "asdfgh", "hunter", "buster", "soccer",
    "harley", "batman", "andrew", "tigger", "sunshine", "iloveyou",
    "2000", "charlie", "robert", "thomas", "hockey", "ranger",
    "daniel", "starwars", "klaster", "112233", "george", "computer",
    "michelle", "jessica", "pepper", "1111", "zxcvbn", "555555",
    "11111111", "131313", "freedom", "777777", "pass", "maggie",
    "159753", "aaaaaa", "ginger", "princess", "joshua", "cheese",
    "amanda", "summer", "love", "ashley", "nicole", "chelsea",
    "biteme", "matthew", "access", "yankees", "987654321", "dallas",
    "austin", "thunder", "taylor", "matrix", "mobilemail", "mom",
    "monitor", "monitoring", "montana", "moon", "moscow", "password1",
    "qwerty123", "admin", "administrator", "root", "toor", "test",
    "test123", "deneme", "sifre", "sifre123", "1234abcd", "parola",
}

def password_strength(pwd):
    """0-100 arasi sifre guc skoru + oneriler."""
    title("SIFRE GUC ANALIZI")
    if not pwd:
        err("Sifre gerekli.")
        return 0
    p = pwd.strip()
    log("TOOLS", f"strength check (len={len(p)})")
    raw(f"   Sifre: {C.B}{'*' * len(p)}{C.END} ({len(p)} karakter)")
    score = 0
    notes = []

    if len(p) >= 8: score += 20
    elif len(p) >= 6: score += 10
    else: notes.append("En az 8 karakter kullan.")

    classes = 0
    if re.search(r"[a-z]", p): classes += 1
    if re.search(r"[A-Z]", p): classes += 1
    if re.search(r"\d", p): classes += 1
    if re.search(r"[^a-zA-Z0-9]", p): classes += 1
    score += classes * 10
    if classes < 3:
        notes.append("Kucuk/buyuk harf, rakam ve sembol karistir.")

    entropy = 0.0
    freq = {}
    for c in p:
        freq[c] = freq.get(c, 0) + 1
    n = len(p)
    for c in freq:
        px = freq[c] / n
        entropy -= px * (px and __import__("math").log2(px))
    score += min(30, int(entropy * 2))
    raw(f"   Shannon entropi: {entropy:.2f} bit/karakter")

    if p.lower() in _WEAK_PASSWORDS:
        score = min(score, 20)
        notes.append("Bu sifre bilinen zayif sifreler listesinde!")
    if p.lower().startswith(("123", "qwe", "abc", "000", "111", "pass", "sifre", "deneme", "admin")):
        score -= 15
        notes.append("Tahmin edilebilir baslangic (123/abc/pass...).")
    if re.match(r"^(\d+)$", p):
        score = min(score, 15)
        notes.append("Yalnizca rakam - cok zayif.")
    if len(set(p)) <= 2 and len(p) >= 4:
        score = min(score, 10)
        notes.append("Cok az farkli karakter (aaaa/1212 tarzi).")
    if re.search(r"(.)\1\1", p):
        score -= 10
        notes.append("Ardisik tekrar eden karakter var.")
    for seq in ("abcdefghijklmnopqrstuvwxyz", "qwertyuiop", "asdfghjkl", "zxcvbnm",
                "0123456789", "!@#$%^&*()"):
        if seq[:6] in p.lower() or seq[::-1][:6] in p.lower():
            score -= 15
            notes.append("Klavye/ardisik dizilim var (qwerty, 123456...).")

    score = max(0, min(100, score))
    if score >= 80: verdict, col = "COK GULCLU", C.G
    elif score >= 60: verdict, col = "GULCLU", C.G
    elif score >= 40: verdict, col = "ORTA", C.Y
    elif score >= 20: verdict, col = "ZAYIF", C.R
    else: verdict, col = "COK ZAYIF", C.R
    raw(f"   Skor: {col}{score}/100 - {verdict}{C.END}")
    for nn in dict.fromkeys(notes):
        warn(f"   - {nn}")
    return score

# ------------------------------------------------------------
# METIN HASH'LEME
# ------------------------------------------------------------
def text_hash(text):
    """Bir metnin tum yaygin hash'lerini uret."""
    title("METIN HASH'LEME")
    if not text:
        err("Metin gerekli.")
        return
    log("TOOLS", f"text hash (len={len(text)})")
    data = text.encode("utf-8")
    algos = [
        ("MD5", lambda: hashlib.md5(data).hexdigest()),
        ("SHA-1", lambda: hashlib.sha1(data).hexdigest()),
        ("SHA-224", lambda: hashlib.sha224(data).hexdigest()),
        ("SHA-256", lambda: hashlib.sha256(data).hexdigest()),
        ("SHA-384", lambda: hashlib.sha384(data).hexdigest()),
        ("SHA-512", lambda: hashlib.sha512(data).hexdigest()),
        ("SHA3-256", lambda: hashlib.sha3_256(data).hexdigest()),
        ("SHA3-512", lambda: hashlib.sha3_512(data).hexdigest()),
        ("BLAKE2b", lambda: hashlib.blake2b(data).hexdigest()),
        ("BLAKE2s", lambda: hashlib.blake2s(data).hexdigest()),
        ("CRC32", lambda: format(binascii.crc32(data) & 0xFFFFFFFF, "08x")),
    ]
    for name, fn in algos:
        try:
            raw(f"   {C.C}{name:<10}{C.END} {fn()}")
        except Exception:
            warn(f"   {name} hesaplanamadi.")
    return None
