# -*- coding: utf-8 -*-
"""tiktok.py - TikTok profil bilgisi ve hesap kontrolu."""
import json
import re

from . import core
from .core import C, err, info, log, ok, raw, title, warn

UA = core.UA


def _get_rehydration(username):
    """TikTok sayfasindaki __UNIVERSAL_DATA_FOR_REHYDRATION__ JSON'ini cek."""
    url = f"https://www.tiktok.com/@{username}"
    text, status, _, _ = core.http_get(url, timeout=15, headers={"User-Agent": UA})
    if status != 200 or not text:
        return None, status
    m = re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', text, re.S)
    if not m:
        m = re.search(r'__UNIVERSAL_DATA_FOR_REHYDRATION__\s*=\s*(\{.*?\});', text, re.S)
    if not m:
        return None, status
    try:
        j = json.loads(m.group(1).strip())
        return j, status
    except Exception:
        return None, status


def _dig(j):
    """defaultScope.webapp.user-detail.userInfo.user kazisi."""
    try:
        return j["defaultScope"]["webapp"]["user-detail"]["userInfo"]["user"]
    except Exception:
        try:
            return j["__DEFAULT_SCOPE__"]["webapp"]["user-detail"]["userInfo"]["user"]
        except Exception:
            return None


def tiktok_user_info(username):
    """TikTok profil bilgisi."""
    title(f"TIKTOK PROFIL: {username}")
    username = username.strip().lstrip("@")
    if not re.match(r"^[A-Za-z0-9._]{2,24}$", username):
        err("Gecersiz TikTok kullanici adi.")
        return None
    log("TIKTOK", f"user info: {username}")

    j, status = _get_rehydration(username)
    u = _dig(j) if j else None
    if not u:
        err(f"Profil verisi alinamadi (HTTP {status}). TikTok engelledi olabilir; "
            f"alternatif: https://www.tiktok.com/@{username}")
        return None
    ok(f"Kullanici: {C.G}@{u.get('uniqueId')}{C.END}")
    raw(f"   Ad:           {u.get('nickname') or '-'}")
    raw(f"   Bio:          {(u.get('signature') or '-')[:200]}")
    stats = u.get("stats") or {}
    raw(f"   Takipci:      {stats.get('followerCount', '-')}")
    raw(f"   Takip:        {stats.get('followingCount', '-')}")
    raw(f"   Begeni:       {stats.get('heartCount', '-')}")
    raw(f"   Video:        {stats.get('videoCount', '-')}")
    if u.get("privateAccount"):
        warn("   Hesap: GIZLI (private)")
    raw(f"   Dogrulanmis:  {'EVET' if u.get('verified') else 'hayir'}")
    if u.get("openFavorite"):
        raw(f"   Favoriler acik: EVET")
    raw(f"   UID:          {u.get('id')}")
    raw(f"   secUid:       {str(u.get('secUid'))[:48]}...")
    if u.get("avatarLarger"):
        raw(f"   Avatar: {u.get('avatarLarger')[:120]}")
    if u.get("signatureLanguage"):
        raw(f"   Bio dili:     {u.get('signatureLanguage')}")
    if u.get("region"):
        raw(f"   Bolge:        {u.get('region')}")
    if u.get("createTime"):
        import datetime
        raw(f"   Hesap olusturma: {datetime.datetime.utcfromtimestamp(u.get('createTime')).strftime('%Y-%m-%d')}")
    if u.get("bioLink") and u.get("bioLink", {}).get("link"):
        raw(f"   Bio link:     {u.get('bioLink', {}).get('link')}")
    log("TIKTOK", f"@{username}: followers={stats.get('followerCount')}")
    return u


def tiktok_check(username):
    """Hesap var mi? (hizli kontrol)"""
    title(f"TIKTOK KONTROL: {username}")
    username = username.strip().lstrip("@")
    if not re.match(r"^[A-Za-z0-9._]{2,24}$", username):
        err("Gecersiz kullanici adi.")
        return None
    j, status = _get_rehydration(username)
    if j and _dig(j):
        ok(f"Hesap VAR: https://www.tiktok.com/@{username}")
        log("TIKTOK", f"check @{username}: EXISTS")
        return True
    if status == 404:
        warn("Hesap bulunamadi (404).")
        return False
    warn(f"TikTok yanit vermedi (HTTP {status}) - engellenmis olabilir.")
    log("TIKTOK", f"check @{username}: HTTP {status}")
    return None
