# -*- coding: utf-8 -*-
"""discord.py - Discord OSINT: token bilgi, kullanici, davet, webhook, bot kontrol."""
import json
import re

from . import core
from .core import C, err, info, log, ok, raw, title, warn

API = "https://discord.com/api/v10"
UA = core.UA

EPOCH = 1420070400000


def _snowflake_time(sf):
    try:
        import datetime
        ms = (int(sf) >> 22) + EPOCH
        return datetime.datetime.utcfromtimestamp(ms / 1000).strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return "-"


def _auth_headers(token):
    return {"Authorization": token, "User-Agent": UA}


def discord_token_info(token):
    """Discord tokeni ile /users/@me sorgusu (kendi hesabin)."""
    title("DISCORD TOKEN BILGISI")
    if not token:
        err("Discord token gerekli.")
        return None
    log("DISCORD", "token info (kendi hesabi)")
    text, status, _, _ = core.http_get(API + "/users/@me", timeout=15,
                                       headers=_auth_headers(token))
    if status == 401:
        err("Token GECERSIZ (401).")
        return None
    if status != 200:
        err(f"API yaniti: HTTP {status} (429=rate limit).")
        return None
    try:
        j = json.loads(text)
    except Exception:
        err("JSON okunamadi.")
        return None
    ok(f"Giris yapildi: {C.G}{j.get('username')}{C.END}")
    raw(f"   ID:        {j.get('id')}")
    raw(f"   Global ad: {j.get('global_name') or '-'}")
    raw(f"   Discriminator: {j.get('discriminator')}")
    raw(f"   E-posta:   {j.get('email') or 'gizli'}")
    if j.get("verified") is not None:
        raw(f"   Dogrulanmis: {'EVET' if j.get('verified') else 'HAYIR'}")
    if j.get("phone"):
        warn(f"   Telefon:   {j.get('phone')}  (!)")
    if j.get("mfa_enabled") is not None:
        raw(f"   MFA:       {'ACIK' if j.get('mfa_enabled') else 'KAPALI (!)'}")
        if not j.get("mfa_enabled"):
            warn("   MFA kapali - hesap riskli!")
    raw(f"   Lokal:     {j.get('locale') or '-'}")
    raw(f"   Premium:   {j.get('premium_type') or 0} (0=yok,2=nitro,3=basic)")
    if j.get("flags"):
        raw(f"   Bayraklar: {j.get('flags')}")
    raw(f"   Hesap olusturma: {_snowflake_time(j.get('id'))}")
    if j.get("bot"):
        raw(f"   BOT:       EVET - bot hesabi")
    log("DISCORD", f"token info: @{j.get('username')} id={j.get('id')}")
    return j


def discord_user_lookup(user_id, token=None):
    """Kullanici ID'si ile arama (bot/oauth gerekir, deneme yapilir)."""
    title(f"DISCORD KULLANICI: {user_id}")
    if not re.match(r"^\d{10,25}$", str(user_id)):
        err("Gecersiz Discord kullanici ID'si (rakam olmali).")
        return None
    headers = {"User-Agent": UA}
    if token:
        headers["Authorization"] = token
    text, status, _, _ = core.http_get(API + f"/users/{user_id}", timeout=15, headers=headers)
    if status == 200:
        try:
            j = json.loads(text)
        except Exception:
            j = None
        if j:
            ok(f"Kullanici: {C.G}{j.get('username')}{C.END}")
            raw(f"   ID:       {j.get('id')}")
            raw(f"   Global:   {j.get('global_name') or '-'}")
            raw(f"   Bot:      {'EVET' if j.get('bot') else 'HAYIR'}")
            if j.get("public_flags"):
                raw(f"   Public flags: {j.get('public_flags')}")
            raw(f"   Olusturma: {_snowflake_time(j.get('id'))}")
            log("DISCORD", f"user lookup: {user_id} -> @{j.get('username')}")
            return j
    elif status == 401:
        warn("401 - Discord user lookup icin bot/oauth token gerekir. Token olmadan calismaz.")
    else:
        err(f"HTTP {status} - kullanici bulunamadi veya erisim yok.")
    return None


def discord_invite_info(code):
    """Davet kodu analizi (public)."""
    title(f"DISCORD DAVET: {code}")
    code = code.strip()
    if "/" in code:
        code = code.rstrip("/").split("/")[-1]
    if not code:
        err("Davet kodu gerekli (ornek: discord).")
        return None
    log("DISCORD", f"invite info: {code}")
    url = API + f"/invites/{code}?with_counts=true&with_expiration=true"
    text, status, _, _ = core.http_get(url, timeout=15,
                                       headers={"User-Agent": UA})
    if status == 404:
        err("Davet gecersiz/suresi dolmus (404).")
        return None
    if status != 200:
        err(f"API yaniti: HTTP {status}.")
        return None
    try:
        j = json.loads(text)
    except Exception:
        err("JSON okunamadi.")
        return None
    g = j.get("guild") or {}
    ch = j.get("channel") or {}
    inv = j.get("inviter") or {}
    ok(f"Sunucu: {C.G}{g.get('name')}{C.END} (id: {g.get('id')})")
    raw(f"   Aciklama:  {g.get('description') or '-'}")
    raw(f"   Uye:       {j.get('approximate_member_count', '-')}  Cevrimici: {j.get('approximate_presence_count', '-')}")
    if g.get("features"):
        raw(f"   Ozellikler: {', '.join(g.get('features', [])[:12])}")
    if g.get("icon"):
        raw(f"   Ikon: https://cdn.discordapp.com/icons/{g.get('id')}/{g.get('icon')}.png")
    if g.get("banner"):
        raw(f"   Banner: https://cdn.discordapp.com/banners/{g.get('id')}/{g.get('banner')}.png")
    if ch:
        raw(f"   Kanal:     {ch.get('name') or '-'} (#{ch.get('id')}) tip:{ch.get('type')}")
    if inv:
        raw(f"   Davet eden: {inv.get('username')} (id: {inv.get('id')})")
    if j.get("expires_at"):
        raw(f"   Bitis:     {j.get('expires_at')}")
    if j.get("target_type") == 2 and j.get("target_user"):
        tu = j["target_user"]
        raw(f"   Hedef kullanici: {tu.get('username')} (id: {tu.get('id')})")
    log("DISCORD", f"invite {code}: {g.get('name')} members={j.get('approximate_member_count')}")
    return j

def _parse_webhook(value):
    """webhook URL veya id/token ayristir."""
    m = re.search(r"webhooks/(\d+)/([A-Za-z0-9_-]+)", value)
    if m:
        return m.group(1), m.group(2)
    parts = value.strip().split("/")
    if len(parts) == 2 and parts[0].isdigit():
        return parts[0], parts[1]
    return None, None


def discord_webhook_info(value):
    """Webhook bilgisi (public, token gerekmez)."""
    title("DISCORD WEBHOOK BILGISI")
    wid, wtok = _parse_webhook(value)
    if not wid:
        err("Webhook URL veya 'id/token' gerekli.")
        return None
    log("DISCORD", f"webhook info: {wid}")
    url = f"{API}/webhooks/{wid}/{wtok}"
    text, status, _, _ = core.http_get(url, timeout=15, headers={"User-Agent": UA})
    if status != 200:
        err(f"Webhook alinamadi (HTTP {status}).")
        return None
    try:
        j = json.loads(text)
    except Exception:
        err("JSON okunamadi.")
        return None
    ok(f"Webhook: {C.G}{j.get('name')}{C.END} (id: {j.get('id')})")
    raw(f"   Tip:       {j.get('type')} (1=incoming)")
    raw(f"   Kanal:     {j.get('channel_id')}")
    raw(f"   Sunucu:    {j.get('guild_id')}")
    if j.get("user"):
        u = j["user"]
        raw(f"   Olusturan: {u.get('username')} (id: {u.get('id')})")
    if j.get("avatar"):
        raw(f"   Avatar: https://cdn.discordapp.com/avatars/{j.get('id')}/{j.get('avatar')}.png")
    if j.get("token"):
        raw(f"   Token:     {j.get('token')[:20]}...")
    log("DISCORD", f"webhook {wid}: {j.get('name')}")
    return j


def discord_webhook_send(value, content, username=None):
    """Webhook ile mesaj gonder."""
    title("DISCORD WEBHOOK GONDER")
    wid, wtok = _parse_webhook(value)
    if not wid:
        err("Webhook URL veya 'id/token' gerekli.")
        return None
    if not content:
        err("Mesaj icerigi gerekli.")
        return None
    log("DISCORD", f"webhook send: {wid}")
    url = f"{API}/webhooks/{wid}/{wtok}"
    payload = {"content": content}
    if username:
        payload["username"] = username[:80]
    text, status, _, hdrs = core.http_request(
        "POST", url, timeout=15,
        headers={"User-Agent": UA, "Content-Type": "application/json"},
        data=payload, raw_resp=True)
    if status in (200, 204):
        ok(f"Mesaj gonderildi! (HTTP {status})")
        log("DISCORD", f"webhook {wid} send OK")
        return True
    err(f"Gonderilemedi (HTTP {status}): {str(text)[:200]}")
    return False


def discord_bot_check(token):
    """Bot tokeni kontrolu + sunucu listesi."""
    title("DISCORD BOT KONTROL")
    if not token:
        err("Bot token gerekli.")
        return None
    log("DISCORD", "bot check")
    text, status, _, _ = core.http_get(API + "/users/@me", timeout=15,
                                       headers=_auth_headers(token))
    if status != 200:
        err(f"Token gecersiz (HTTP {status}).")
        return None
    try:
        a = json.loads(text)
    except Exception:
        err("JSON okunamadi.")
        return None
    if not a.get("bot"):
        warn("Bu bir BOT tokeni degil (normal kullanici tokeni).")
    ok(f"Bot: {C.G}{a.get('username')}{C.END} (id: {a.get('id')})")
    raw(f"   Global:     {a.get('global_name') or '-'}")
    raw(f"   Public bot: {'EVET' if a.get('public_flags') else '-'}")
    raw(f"   Olusturma:  {_snowflake_time(a.get('id'))}")
    gtext, gstatus, _, _ = core.http_get(API + "/users/@me/guilds", timeout=15,
                                         headers=_auth_headers(token))
    if gstatus == 200:
        try:
            guilds = json.loads(gtext)
        except Exception:
            guilds = []
        raw(f"   Sunucu sayisi: {len(guilds)}")
        for g in guilds[:25]:
            raw(f"     - {g.get('name')} (id: {g.get('id')}, uye: {g.get('approximate_member_count', '-')})")
        if len(guilds) > 25:
            raw(f"     ... ve {len(guilds) - 25} sunucu daha")
    else:
        warn("Sunucu listesi alinamadi (bot yetkisi/guilds scope gerekir).")
    log("DISCORD", f"bot {a.get('id')}: {a.get('username')} guilds={len(guilds) if gstatus == 200 else '?'}")
    return a
