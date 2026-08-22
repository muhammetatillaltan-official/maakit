# -*- coding: utf-8 -*-
"""discord.py - Discord OSINT: token bilgi, kullanici, davet, webhook, bot kontrol."""
import json
import os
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


# ============================================================
# WEBHOOK GELISMIS: silme, embed, username/avatar/tts
# ============================================================
def discord_webhook_delete(value):
    """Webhook'u kalici olarak sil."""
    title("DISCORD WEBHOOK SIL")
    wid, wtok = _parse_webhook(value)
    if not wid:
        err("Webhook URL veya 'id/token' gerekli.")
        return None
    if wid and wtok:
        cnf = input(f"Cidden webhook {wid} silinsin mi? [e/H]: ").strip().lower()
        if cnf not in ("e", "evet", "y", "yes"):
            warn("Iptal edildi.")
            return None
    url = f"{API}/webhooks/{wid}/{wtok}"
    text, status, _, _ = core.http_request("DELETE", url, timeout=15,
                                           headers={"User-Agent": UA},
                                           raw_resp=True)
    if status == 204:
        ok(f"Webhook {wid} SILINDI.")
        log("DISCORD", f"webhook {wid} deleted")
        return True
    err(f"Silinemedi (HTTP {status}).")
    return False


def discord_webhook_send_embed(value, title_text, description, color=0x5865F2,
                               fields=None, footer=None, username=None,
                               avatar_url=None, timestamp=True):
    """Webhook ile embed (renkli kart) gonder."""
    title("DISCORD WEBHOOK EMBED")
    wid, wtok = _parse_webhook(value)
    if not wid:
        err("Webhook URL veya 'id/token' gerekli.")
        return None
    if not title_text and not description:
        err("Baslik veya aciklama gerekli.")
        return None
    log("DISCORD", f"webhook embed send: {wid}")
    embed = {"title": str(title_text)[:256], "description": str(description)[:4096],
             "color": int(color) & 0xFFFFFF}
    if timestamp:
        import datetime as _dt
        embed["timestamp"] = _dt.datetime.utcnow().isoformat() + "Z"
    if fields:
        fl = []
        for k, v in fields[:25]:
            fl.append({"name": str(k)[:256], "value": str(v)[:1024], "inline": True})
        if fl:
            embed["fields"] = fl
    if footer:
        embed["footer"] = {"text": str(footer)[:2048]}
    payload = {"embeds": [embed]}
    if username:
        payload["username"] = username[:80]
    if avatar_url:
        payload["avatar_url"] = avatar_url[:2048]
    url = f"{API}/webhooks/{wid}/{wtok}"
    text, status, _, _ = core.http_request(
        "POST", url, timeout=15,
        headers={"User-Agent": UA, "Content-Type": "application/json"},
        data=payload, raw_resp=True)
    if status in (200, 204):
        ok("Embed gonderildi!")
        log("DISCORD", f"webhook {wid} embed OK")
        return True
    err(f"Gonderilemedi (HTTP {status}): {str(text)[:200]}")
    return False


# ============================================================
# FAST URL SNIPER (Discord davet/vanity kod avi -> webhook)
# ============================================================
def _is_invite_json(body, status):
    """Discord davet yaniti gercekten JSON mu? (Cloudflare/HTML yanitlarini ayikla)."""
    if not body or not str(body).lstrip().startswith(("{", "[")):
        return False
    try:
        j = json.loads(body)
    except Exception:
        return False
    if isinstance(j, dict):
        # gecerli davet: code alani veya hata mesaji (unknown invite) icerir
        return "code" in j or "message" in j or "guild" in j or "channel" in j
    return True


def _sniper_codes(source=None, pattern=None, max_total=50000):
    """Aday kodlari topla: dosya, virgullu liste veya desen uretici."""
    codes = set()

    def _ok(c):
        return bool(c) and re.match(r"^[A-Za-z0-9]{2,16}$", c)

    if pattern:
        # Desen: "m{k4}" -> m0000..m9999 | "ab{4}" | "{3}xyz"
        m = re.search(r"\{(\d+)\}", pattern)
        if m:
            ln = int(m.group(1))
            if 1 <= ln <= 8:
                prefix, suffix = pattern.split(m.group(0), 1)
                limit = min(10 ** ln, max_total)
                for i in range(limit):
                    c = prefix + str(i).zfill(ln) + suffix
                    if _ok(c):
                        codes.add(c)
                    if len(codes) >= max_total:
                        break
            else:
                raise ValueError("Desen uzunlugu 1-8 arasi olmali (ornek: maakit{4})")
        else:
            raise ValueError("Desende {n} kullanilmali (ornek: {4}, maakit{3})")
    elif source:
        src = source.strip()
        if os.path.isfile(src):
            with open(src, "r", encoding="utf-8", errors="replace") as f:
                for line in f:
                    c = line.strip()
                    if _ok(c):
                        codes.add(c)
                    if len(codes) >= max_total:
                        break
        else:
            for c in src.replace(",", " ").split():
                c = c.strip()
                if _ok(c):
                    codes.add(c)
    else:
        raise ValueError("Kaynak gerekli: dosya yolu, virgullu kodlar veya desen ({n}).")
    return sorted(codes)


def discord_url_sniper(webhook=None, source=None, pattern=None, threads=None,
                       delay=None, out=None, notify=True, verbose=False):
    """Discord davet kodu sniper: aday kodlari hizla dene, müsait olanlari
    webhook'a bildir. 404 = MUSAIT (alınabilir), 200 = dolu, 429 = hiz siniri."""
    import queue
    import threading
    import time

    if threads is None:
        threads = core.get_cfg("threads")
    if delay is None:
        delay = core.get_cfg("delay")

    title("DISCORD URL SNIPER (hizli kod avi)")
    if webhook:
        raw(f"   Webhook bildirim: {C.G}ACIK{C.END}")
    raw(f"   Thread: {threads}  Delay: {delay}s")
    codes = _sniper_codes(source, pattern)
    if not codes:
        err("Aday kod bulunamadi. Kaynak veya desen verin (ornek: maakit{4}).")
        return None
    ok(f"{len(codes)} aday kod hazir.")
    log("DISCORD", f"sniper start: {len(codes)} codes threads={threads}")

    q = queue.Queue()
    for c in codes:
        q.put(c)
    results = {"available": [], "taken": 0, "blocked": 0, "errors": 0}
    lock = threading.Lock()
    pause_until = [0.0]
    stop = [False]
    counter = core.Counter(len(codes), "SNIPER")
    found = []

    def _notify(code):
        if not (notify and webhook):
            return
        try:
            discord_webhook_send_embed(
                webhook,
                "🎯 URL SNIPER — MUSAIT KOD",
                f"Kod: `{code}`\nLink: https://discord.gg/{code}\n"
                f"Tarama: {counter.total} aday, {counter.done} kontrol, {time.time()-counter._start:.0f}s",
                color=0x00FF00, username="MAAKIT Sniper",
                footer="MAAKIT Multi-Tool")
        except Exception:
            pass

    def _check(code):
        while True:
            t = 0.0
            with lock:
                if time.time() < pause_until[0]:
                    t = pause_until[0] - time.time()
            if t > 0:
                time.sleep(min(t, 2.0))
                continue
            try:
                text, status, _, hdrs = core.http_get(
                    API + f"/invites/{code}", timeout=10,
                    headers={"User-Agent": UA}, raw_resp=True)
            except Exception:
                return None
            if status == 429:
                ra = 1
                try:
                    ra = int(hdrs.get("Retry-After", "1") or "1")
                except Exception:
                    pass
                with lock:
                    pause_until[0] = max(pause_until[0], time.time() + ra + 0.3)
                time.sleep(min(ra + 0.3, 5.0))
                continue
            return text, status, hdrs

    def _worker():
        while not stop[0]:
            try:
                code = q.get_nowait()
            except queue.Empty:
                return
            r = _check(code)
            if r is None:
                with lock:
                    results["errors"] += 1
                counter.tick(hit=False)
                continue
            body, status, hdrs = r
            valid = _is_invite_json(body, status)
            if status == 404:
                with lock:
                    results["available"].append(code)
                if verbose:
                    warn(f"   [BOŞ] {code} -> MUSAIT (https://discord.gg/{code})")
                _notify(code)
                found.append(code)
                counter.tick(hit=True)
            elif status == 200 and valid:
                with lock:
                    results["taken"] += 1
                counter.tick(hit=False)
            elif status == 429:
                with lock:
                    results["blocked"] += 1
                counter.tick(hit=False)
            else:
                # JSON olmayan yanit (Cloudflare/challenge/sayfa) -> engelli
                with lock:
                    results["blocked"] += 1
                counter.tick(hit=False)
            if delay > 0:
                time.sleep(delay)
            if verbose and counter.done % 50 == 0:
                info(counter.summary())

    workers = []
    for _ in range(max(1, min(threads, 200))):
        th = threading.Thread(target=_worker, daemon=True)
        th.start()
        workers.append(th)
    for th in workers:
        th.join()

    raw()
    ok(f"TAMAMLANDI: {len(codes)} aday tarandi.")
    raw(f"   {C.G}MUSAIT:  {len(results['available'])}{C.END}")
    raw(f"   {C.D}Dolu:    {results['taken']}{C.END}")
    raw(f"   {C.Y}Engelli: {results['blocked']}{C.END}")
    raw(f"   {C.R}Hata:    {results['errors']}{C.END}")
    raw(f"   Sure:    {counter.elapsed():.1f}s")
    if results["available"]:
        ok("MUSait kodlar:")
        for c in results["available"]:
            raw(f"   {C.G}https://discord.gg/{c}{C.END}")
        if out:
            try:
                with open(out, "w", encoding="utf-8") as f:
                    f.write("\n".join("https://discord.gg/" + c for c in results["available"]) + "\n")
                ok(f"Musait kodlar kaydedildi: {out}")
            except Exception as e:
                err(f"Kayit hatasi: {e}")
    log("DISCORD", f"sniper done: available={len(results['available'])} taken={results['taken']}")
    return results


# ============================================================
# DISCORD URL SWAPPER (webhook mesajinda link degistirici)
# ============================================================
_INVITE_RE = re.compile(
    r"(?:https?://)?(?:discord(?:app)?\.com/(?:invite/|channels/)|discord\.gg/)([A-Za-z0-9_-]{2,16})",
    re.I)

def _extract_urls(text, mode, find):
    items = []
    if mode in ("invite", "dc", "discord"):
        for m in _INVITE_RE.finditer(text):
            code = m.group(1)
            items.append((m.group(0), code))
        return items
    if mode in ("domain", "host"):
        if not find:
            raise ValueError("domain modu icin bulunacak alan adi gerekli (ornek: ornek.com).")
        pat = re.compile(r"https?://[^\s\"'<>()]*?" + re.escape(find) + r"[^\s\"'<>()]*", re.I)
        for m in pat.finditer(text):
            items.append((m.group(0), m.group(0)))
        return items
    if mode in ("any", "all"):
        pat = re.compile(r"https?://[^\s\"'<>()]+", re.I)
        for m in pat.finditer(text):
            items.append((m.group(0), m.group(0)))
        return items
    raise ValueError("mod: invite | domain | any")


def discord_url_swapper(webhook=None, source=None, mode="invite", find=None,
                        replace=None, keep_original=True, out=None,
                        username=None, send=True):
    """Webhook mesaji icin URL degistirici:
    - invite modu: discord.gg/discord.com invite linklerini degistir
      (replace verilirse kodlar yeni domain'e tasinir: replace/<kod>)
    - domain modu: belirli bir alan adinin tum linklerini degistir
    - any modu: tum http(s) linklerini degistir"""
    import os as _os
    title("DISCORD URL SWAPPER (link degistirici)")
    if not source:
        err("Kaynak gerekli: dosya yolu veya metin.")
        return None
    if _os.path.isfile(source):
        with open(source, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
        src_name = f"dosya: {source}"
    else:
        text = source
        src_name = "metin"
    if not replace:
        replace = input("Yeni URL (orn. https://site.com): ").strip()
    if not replace:
        err("Degistirme URL'si gerekli.")
        return None
    replace = replace.rstrip("/")

    items = _extract_urls(text, mode, find)
    if not items:
        warn("Eslesen URL bulunamadi - mesaj degismeden gonderilecek.")
        swapped = text
    else:
        swapped = text
        ok(f"{len(items)} URL eslesmesi bulundu:")
        for orig, code in items:
            if mode in ("invite", "dc", "discord"):
                new = replace + "/" + code if code else replace
            else:
                new = replace
            if orig != new:
                swapped = swapped.replace(orig, new)
            raw(f"   {C.D}{orig}{C.END}  ->  {C.G}{new}{C.END}")
        if keep_original:
            swapped += f"\n\n(degistirilen orijinaller: {', '.join(o for o, _ in items[:10])})"

    if out:
        try:
            with open(out, "w", encoding="utf-8") as f:
                f.write(swapped)
            ok(f"Degistirilmis icerik kaydedildi: {out}")
        except Exception as e:
            err(f"Kayit hatasi: {e}")

    if send and webhook:
        ok("Webhook'a gonderiliyor...")
        discord_webhook_send(webhook, swapped, username=username)
        log("DISCORD", f"swapper send: {len(items)} urls swapped")
    elif send:
        ok("Webhook verilmedi - icerik yalnizca ekranda (yukarida).")
    return {"count": len(items), "text": swapped}


# mevcut send fonksiyonunu genislet: avatar_url + tts destegi
_send_orig = discord_webhook_send


def _send_patched(value, content, username=None, avatar_url=None, tts=False):
    """Genisletilmis webhook send (username + avatar + tts)."""
    wid, wtok = _parse_webhook(value)
    if not wid or not content:
        return _send_orig(value, content, username)
    url = f"{API}/webhooks/{wid}/{wtok}"
    payload = {"content": content, "tts": bool(tts)}
    if username:
        payload["username"] = username[:80]
    if avatar_url:
        payload["avatar_url"] = avatar_url[:2048]
    text, status, _, _ = core.http_request(
        "POST", url, timeout=15,
        headers={"User-Agent": UA, "Content-Type": "application/json"},
        data=payload, raw_resp=True)
    if status in (200, 204):
        ok(f"Mesaj gonderildi! (HTTP {status})")
        log("DISCORD", f"webhook {wid} send OK")
        return True
    err(f"Gonderilemedi (HTTP {status}): {str(text)[:200]}")
    return False


discord_webhook_send = _send_patched
