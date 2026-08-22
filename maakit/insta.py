# -*- coding: utf-8 -*-
"""insta.py - Instagram profil bilgisi ve hesap kontrolu."""
import json
import re

from . import core
from .core import C, err, info, log, ok, raw, title, warn

UA = core.UA
_IG_HEADERS = {
    "User-Agent": UA,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "X-Requested-With": "XMLHttpRequest",
}


def _fetch_web_profile(username):
    """Sayfa tabanli profil verisi (giris gerektirmez)."""
    url = f"https://www.instagram.com/{username}/"
    text, status, _, _ = core.http_get(url, timeout=15, headers=_IG_HEADERS)
    if status != 200 or not text:
        return None, status
    try:
        m = re.search(r'window\._sharedData\s*=\s*(\{.*?\});\s*</script>', text, re.S)
        if m:
            j = json.loads(m.group(1))
            u = j.get("entry_data", {}).get("ProfilePage", [{}])[0].get("graphql", {}).get("user")
            if u:
                return u, status
    except Exception:
        pass
    try:
        ld = re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S)
        for chunk in ld:
            j = json.loads(chunk)
            if isinstance(j, dict) and j.get("@type") in ("ProfilePage", "Person"):
                return j, status
    except Exception:
        pass
    return None, status


def _fetch_api_profile(username):
    """web_profile_info API denemesi (giris gerektirmez, bazen calisir)."""
    url = "https://www.instagram.com/api/v1/users/web_profile_info/?username=" + username
    h = dict(_IG_HEADERS)
    h["x-ig-app-id"] = "936619743392459"
    text, status, _, _ = core.http_get(url, timeout=15, headers=h)
    if status == 200 and text:
        try:
            j = json.loads(text)
            u = j.get("data", {}).get("user")
            if u:
                return u
        except Exception:
            pass
    return None


def insta_user_info(username):
    """Instagram profil bilgisi."""
    title(f"INSTAGRAM PROFIL: {username}")
    username = username.strip().lstrip("@")
    if not re.match(r"^[A-Za-z0-9._]{1,30}$", username):
        err("Gecersiz Instagram kullanici adi.")
        return None
    log("INSTA", f"user info: {username}")

    u = _fetch_api_profile(username)
    src = "API"
    if not u:
        u, status = _fetch_web_profile(username)
        src = "web"
    if not u:
        err(f"Profil bulunamadi veya Instagram engelledi. "
            f"(alternatif: https://www.instagram.com/{username}/) ")
        return None

    if src == "API":
        info("Kaynak: web_profile_info API")
    else:
        info("Kaynak: sayfa parse (web)")

    if isinstance(u, dict) and u.get("username"):
        ok(f"Kullanici: {C.G}@{u.get('username')}{C.END}")
        raw(f"   Ad:          {u.get('full_name') or '-'}")
        raw(f"   Bio:         {(u.get('biography') or '-')[:200]}")
        raw(f"   Takipci:     {u.get('edge_followed_by', {}).get('count') or u.get('followers') or '-'}")
        raw(f"   Takip:       {u.get('edge_follow', {}).get('count') or u.get('following') or '-'}")
        raw(f"   Gonderi:     {u.get('edge_owner_to_timeline_media', {}).get('count') or u.get('media_count') or '-'}")
        if u.get("is_private"):
            warn("   Hesap: GIZLI (private)")
        else:
            raw("   Hesap: Acik")
        raw(f"   Dogrulanmis: {'EVET' if u.get('is_verified') else 'hayir'}")
        if u.get("category"):
            raw(f"   Kategori:    {u.get('category')}")
        if u.get("external_url"):
            raw(f"   Dis baglanti: {u.get('external_url')}")
        if u.get("business_category_name"):
            raw(f"   Isletme:     {u.get('business_category_name')}")
        if u.get("is_business_account"):
            raw(f"   Isletme hesabi: EVET")
        if u.get("city_name"):
            raw(f"   Sehir:       {u.get('city_name')} ({u.get('country_name') or '-'})")
        if u.get("bio_links"):
            for bl in u.get("bio_links", []):
                raw(f"   Bio link:    {bl.get('url')}")
        if u.get("pk"):
            raw(f"   Numarasi:    {u.get('pk')}")
        if u.get("profile_pic_url_hd"):
            raw(f"   Foto: {u.get('profile_pic_url_hd')[:120]}")
        media = u.get("edge_owner_to_timeline_media", {}).get("edges", [])
        if media:
            raw(f"   Son gonderiler ({min(6, len(media))}):")
            for e in media[:6]:
                n = e.get("node", {})
                cap = (n.get("edge_media_to_caption", {}).get("edges") or [{}])[0].get("node", {}).get("text", "")
                raw(f"     - {n.get('shortcode')}  begeni:{n.get('edge_liked_by', {}).get('count', '-')}  {cap[:60]}")
        log("INSTA", f"@{username}: followers={u.get('edge_followed_by', {}).get('count')}")
        return u

    # ld+json veya diger format
    ok(f"Kullanici: {C.G}{username}{C.END}")
    for k in ("name", "description", "url", "image"):
        if u.get(k):
            raw(f"   {k}: {str(u.get(k))[:150]}")
    log("INSTA", f"@{username}: ld+json")
    return u


def insta_check(username):
    """Hesap var mi? (hizli kontrol)"""
    title(f"INSTAGRAM KONTROL: {username}")
    username = username.strip().lstrip("@")
    if not re.match(r"^[A-Za-z0-9._]{1,30}$", username):
        err("Gecersiz kullanici adi.")
        return None
    url = f"https://www.instagram.com/{username}/"
    text, status, _, _ = core.http_get(url, timeout=15, headers=_IG_HEADERS)
    if status == 200 and text:
        if "The link you followed may be broken" in text or "Page Not Found" in text:
            warn("Hesap BULUNAMADI (Instagram 'sayfa yok' dondurdu).")
            return False
        ok(f"Hesap VAR: https://www.instagram.com/{username}/ (HTTP {status})")
        log("INSTA", f"check @{username}: EXISTS")
        return True
    if status == 404:
        warn("Hesap bulunamadi (404).")
        return False
    warn(f"Instagram yanit vermedi (HTTP {status}) - engellenmis olabilir.")
    log("INSTA", f"check @{username}: HTTP {status}")
    return None
