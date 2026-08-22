# -*- coding: utf-8 -*-
"""social.py - cok platformlu sosyal medya kesfi: YouTube, X, Reddit, Telegram,
Snapchat, WhatsApp, Pinterest, Twitch, Steam, Spotify, GitLab, LinkedIn,
Facebook, Threads, Tumblr, VK, Bluesky, SoundCloud, Vimeo ve daha fazlasi.
Sifir bagimlilik (yalnizca stdlib + core.http_get)."""
import concurrent.futures as cf
import datetime
import json
import re
import urllib.parse

from . import core
from .core import C, err, info, log, ok, raw, title, warn

UA = core.UA
_META_HEADERS = {
    "User-Agent": UA,
    "Accept-Language": "en-US,en;q=0.9,tr;q=0.8",
}

# ------------------------------------------------------------
# PLATFORM TABLOSU: (isim, kontrol URL sablonu, var olma statusu)
# hit: 200 -> sayfa 200 donerse VAR ; 404 -> sayfa 404 donerse VAR (ters)
# ------------------------------------------------------------
SOCIAL_PLATFORMS = {
    "youtube":   ("YouTube",     "https://www.youtube.com/@{u}", 200),
    "twitter":   ("X/Twitter",   "https://x.com/{u}", 200),
    "reddit":    ("Reddit",      "https://www.reddit.com/user/{u}/", 200),
    "telegram":  ("Telegram",    "https://t.me/{u}", 200),
    "snapchat":  ("Snapchat",    "https://www.snapchat.com/add/{u}", 200),
    "whatsapp":  ("WhatsApp",    "https://wa.me/{u}", 200),
    "pinterest": ("Pinterest",   "https://www.pinterest.com/{u}/", 200),
    "twitch":    ("Twitch",      "https://www.twitch.tv/{u}", 200),
    "steam":     ("Steam",       "https://steamcommunity.com/id/{u}", 200),
    "spotify":   ("Spotify",     "https://open.spotify.com/user/{u}", 200),
    "gitlab":    ("GitLab",      "https://gitlab.com/{u}", 200),
    "linkedin":  ("LinkedIn",    "https://www.linkedin.com/in/{u}", 200),
    "facebook":  ("Facebook",    "https://www.facebook.com/{u}", 200),
    "threads":   ("Threads",     "https://www.threads.net/@{u}", 200),
    "tumblr":    ("Tumblr",      "https://{u}.tumblr.com", 200),
    "vk":        ("VK",          "https://vk.com/{u}", 200),
    "bluesky":   ("Bluesky",     "https://bsky.app/profile/{u}", 200),
    "soundcloud":("SoundCloud",  "https://soundcloud.com/{u}", 200),
    "vimeo":     ("Vimeo",       "https://vimeo.com/{u}", 200),
    "medium":    ("Medium",      "https://medium.com/@{u}", 200),
    "deviantart":("DeviantArt",  "https://www.deviantart.com/{u}", 200),
    "pixelfed":  ("PixelFed",    "https://pixelfed.social/{u}", 200),
    "dribbble":  ("Dribbble",    "https://dribbble.com/{u}", 200),
    "behance":   ("Behance",     "https://www.behance.net/{u}", 200),
    "flickr":    ("Flickr",      "https://www.flickr.com/people/{u}/", 200),
    "patreon":   ("Patreon",     "https://www.patreon.com/{u}", 200),
    "keybase":   ("Keybase",     "https://keybase.io/{u}", 200),
    "gravatar":  ("Gravatar",    "https://gravatar.com/{u}", 200),
    "hackernews":("HackerNews",  "https://news.ycombinator.com/user?id={u}", 200),
    "vscop":     ("VSCO",        "https://vsco.co/{u}/gallery", 200),
}

# Heuristik platformlar: redirect/login sayfasina dusenler
_HEURISTIC = {"linkedin", "facebook", "twitter", "snapchat", "whatsapp"}

_ALIASES = {
    "x": "twitter", "xtwitter": "twitter",
    "yt": "youtube", "tube": "youtube",
    "tg": "telegram", "red": "reddit", "sc": "snapchat",
    "wa": "whatsapp", "pin": "pinterest", "tv": "twitch",
    "steamid": "steam", "sp": "spotify", "gl": "gitlab",
    "li": "linkedin", "in": "linkedin", "fb": "facebook",
    "t": "threads", "tt": "tumblr", "vkcom": "vk",
    "bsky": "bluesky", "sc": "soundcloud", "vm": "vimeo",
    "md": "medium", "da": "deviantart", "dr": "dribbble",
    "bh": "behance", "fl": "flickr", "pt": "patreon",
    "kb": "keybase", "gv": "gravatar", "hn": "hackernews",
}

def normalize_platform(name):
    n = name.strip().lower().replace(" ", "").replace("-", "").replace("_", "")
    if n in SOCIAL_PLATFORMS:
        return n
    if n in _ALIASES:
        return _ALIASES[n]
    return None

def platform_list():
    return sorted(SOCIAL_PLATFORMS.keys())

# ------------------------------------------------------------
# GENEL KONTROL
# ------------------------------------------------------------
def _username_ok(name):
    return bool(name) and len(name) <= 64 and not any(ch in name for ch in " /?#")

def social_check(platform, username):
    """Tek platformda kullanici var mi? True/False/None doner."""
    key = normalize_platform(platform)
    if not key:
        err(f"Bilinmeyen platform: {platform}  (secenekler: {', '.join(platform_list())})")
        return None
    disp, tpl, hit = SOCIAL_PLATFORMS[key]
    username = username.strip().lstrip("@/")
    if not _username_ok(username):
        err("Gecersiz kullanici adi.")
        return None
    url = tpl.format(u=username)
    title(f"{disp} KONTROL: {username}")
    log("SOCIAL", f"check {key} {username}")
    text, status, final_url, _ = core.http_get(url, timeout=15, headers=_META_HEADERS)
    if status in (0, 403, 429):
        warn(f"{disp} yanit vermedi (HTTP {status}) - engellenmis olabilir.")
        return None
    if key in _HEURISTIC:
        exists = _heuristic_exists(key, status, final_url, text, username)
    else:
        exists = (status == hit)
    if exists:
        ok(f"VAR: {url}")
        log("SOCIAL", f"{key} {username}: EXISTS (HTTP {status})")
        return True
    warn(f"BULUNAMADI: {url} (HTTP {status})")
    log("SOCIAL", f"{key} {username}: NOT FOUND (HTTP {status})")
    return False


def _heuristic_exists(key, status, final_url, text, username):
    """Redirect/login sayfalari icin varlik sezgisel kontrolu."""
    if status == 404:
        return False
    if status == 200 and text:
        low = text.lower()
        if key == "linkedin":
            if "page not found" in low or "unavailable" in low or "joined linkedin" in low:
                return False
            if username.lower() in low:
                return True
            return bool(re.search(r'og:title[^>]+content="[^"]*'+re.escape(username), low, re.I))
        if key == "facebook":
            if "page not found" in low or "content isn't available" in low or "isn't available" in low:
                return False
            if username.lower() in low:
                return True
        if key == "twitter":
            if "this account doesn" in low or "doesn’t exist" in low or "page doesn" in low:
                return False
            if "og:title" in low:
                m = re.search(r'content="([^"]*)"', low.split("og:title")[1] if "og:title" in low else "")
                return bool(m and "@" in m.group(1))
            return username.lower() in low
        if key == "snapchat":
            return "user not found" not in low and "sorry" not in low and username.lower() in low
        if key == "whatsapp":
            return status == 200 and text is not None
    if status in (301, 302, 303, 307, 308):
        fu = (final_url or "").lower()
        if key in ("linkedin", "facebook", "twitter"):
            return "login" not in fu and "signup" not in fu
        return True
    return False


# ------------------------------------------------------------
# OZEL BILGI FONKSIYONLARI (public API'ler)
# ------------------------------------------------------------
def _scrape_meta(text, username):
    """og:title / og:description / og:image cek."""
    out = {}
    if not text:
        return out
    t = text[:400_000]
    m = re.search(r'<meta[^>]+property="og:title"[^>]+content="([^"]*)"', t, re.I)
    if not m:
        m = re.search(r'<meta[^>]+name="twitter:title"[^>]+content="([^"]*)"', t, re.I)
    if m:
        out["title"] = m.group(1)[:150]
    m = re.search(r'<meta[^>]+property="og:description"[^>]+content="([^"]*)"', t, re.I)
    if not m:
        m = re.search(r'<meta[^>]+name="description"[^>]+content="([^"]*)"', t, re.I)
    if m:
        out["desc"] = m.group(1)[:300]
    m = re.search(r'<meta[^>]+property="og:image"[^>]+content="([^"]*)"', t, re.I)
    if m:
        out["image"] = m.group(1)[:150]
    m = re.search(r'<title[^>]*>(.*?)</title>', t, re.I | re.S)
    if m and "title" not in out:
        out["title"] = m.group(1).strip()[:150]
    return out


def reddit_info(username):
    """Reddit about.json (public)."""
    title(f"REDDIT PROFIL: {username}")
    url = "https://www.reddit.com/user/" + username + "/about.json"
    text, status, _, _ = core.http_get(url, timeout=15, headers=_META_HEADERS)
    if status != 200 or not text:
        err(f"Profil alinamadi (HTTP {status}).")
        return None
    try:
        d = json.loads(text).get("data", {})
    except Exception:
        err("JSON okunamadi.")
        return None
    ok(f"Kullanici: {C.G}u/{d.get('name')}{C.END} (id: {d.get('id')})")
    raw(f"   Ad basligi:  {d.get('title') or '-'}")
    raw(f"   Karma:       post {d.get('link_karma', 0)} / yorum {d.get('comment_karma', 0)}")
    if d.get("is_gold"):
        raw("   Premium:     EVET")
    raw(f"   Dogrulama:   {'EVET' if d.get('verified') else 'hayir'}")
    raw(f"   Olusturma:   {datetime.datetime.utcfromtimestamp(d.get('created_utc', 0)).strftime('%Y-%m-%d') if d.get('created_utc') else '-'}")
    if d.get("subreddit", {}).get("subscribers"):
        raw(f"   Takipci:     {d['subreddit']['subscribers']}")
    if d.get("public_description"):
        raw(f"   Bio:         {d['public_description'][:200]}")
    log("SOCIAL", f"reddit {username}: karma={d.get('link_karma', 0)}")
    return d


def telegram_info(username):
    """Telegram kanal bilgisi (t.me/s/ onizleme)."""
    title(f"TELEGRAM KANAL: {username}")
    url = f"https://t.me/s/{username}"
    text, status, _, _ = core.http_get(url, timeout=15, headers=_META_HEADERS)
    if status != 200 or not text:
        err(f"Kanal alinamadi (HTTP {status}).")
        return None
    m = re.search(r'<meta[^>]+property="og:title"[^>]+content="([^"]*)"', text, re.I)
    title_txt = m.group(1).strip() if m else username
    m = re.search(r'<meta[^>]+property="og:description"[^>]+content="([^"]*)"', text, re.I)
    desc = m.group(1).strip() if m else "-"
    m = re.search(r'<meta[^>]+property="og:image"[^>]+content="([^"]*)"', text, re.I)
    img = m.group(1) if m else None
    members = None
    mm = re.search(r'([\d\s.,]+)\s*(subscriber|member|abone)s?', text, re.I)
    if mm:
        members = mm.group(1).strip()
    ok(f"Kanal: {C.G}{title_txt}{C.END}")
    raw(f"   Kullanici:   @{username}")
    if members:
        raw(f"   Abone:       {members}")
    raw(f"   Aciklama:    {desc[:250]}")
    if img:
        raw(f"   Foto: {img[:120]}")
    log("SOCIAL", f"telegram {username}: {title_txt}")
    return {"username": username, "title": title_txt, "desc": desc, "members": members}


def gitlab_info(username):
    """GitLab API v4 (public)."""
    title(f"GITLAB PROFIL: {username}")
    url = "https://gitlab.com/api/v4/users?username=" + urllib.parse.quote(username)
    text, status, _, _ = core.http_get(url, timeout=15, headers=_META_HEADERS)
    if status != 200 or not text:
        err(f"Profil alinamadi (HTTP {status}).")
        return None
    try:
        arr = json.loads(text)
        d = arr[0] if arr else None
    except Exception:
        d = None
    if not d:
        err("Kullanici bulunamadi.")
        return None
    ok(f"Kullanici: {C.G}@{d.get('username')}{C.END} (id: {d.get('id')})")
    raw(f"   Ad:          {d.get('name') or '-'}")
    raw(f"   Durum:       {d.get('state')}")
    if d.get("bio"):
        raw(f"   Bio:         {d['bio'][:200]}")
    if d.get("location"):
        raw(f"   Konum:       {d['location']}")
    if d.get("public_email"):
        raw(f"   E-posta:     {d['public_email']}")
    raw(f"   Web:         {d.get('web_url')}")
    raw(f"   Olusturma:   {str(d.get('created_at'))[:10]}")
    log("SOCIAL", f"gitlab {username}: id={d.get('id')}")
    return d


def bluesky_info(username):
    """Bluesky public API (app.bsky.actor.getProfile)."""
    title(f"BLUESKY PROFIL: {username}")
    url = ("https://public.api.bsky.app/xrpc/app.bsky.actor.getProfile?actor="
           + urllib.parse.quote(username))
    text, status, _, _ = core.http_get(url, timeout=15, headers=_META_HEADERS)
    if status != 200 or not text:
        err(f"Profil alinamadi (HTTP {status}).")
        return None
    try:
        d = json.loads(text)
    except Exception:
        err("JSON okunamadi.")
        return None
    ok(f"Kullanici: {C.G}{d.get('displayName') or d.get('handle')}{C.END} (@{d.get('handle')})")
    raw(f"   DID:         {d.get('did')}")
    raw(f"   Takipci:     {d.get('followersCount', '-')}  Takip: {d.get('followsCount', '-')}")
    raw(f"   Gonderi:     {d.get('postsCount', '-')}")
    raw(f"   Aciklama:    {(d.get('description') or '-')[:250]}")
    raw(f"   Dogrulandi:  {'EVET' if d.get('verified') else 'hayir'}")
    if d.get("createdAt"):
        raw(f"   Olusturma:   {str(d['createdAt'])[:10]}")
    log("SOCIAL", f"bluesky {username}: followers={d.get('followersCount')}")
    return d


def youtube_info(username):
    """YouTube kanal bilgisi (ytInitialData parse)."""
    title(f"YOUTUBE KANAL: {username}")
    url = f"https://www.youtube.com/@{username}"
    text, status, _, _ = core.http_get(url, timeout=15, headers=_META_HEADERS)
    if status != 200 or not text:
        err(f"Kanal alinamadi (HTTP {status}).")
        return None
    name = subs = videos = None
    m = re.search(r'"channelMetadataRenderer":\s*\{.*?"title":\s*"((?:[^"\\]|\\.)*)"', text, re.S)
    if m:
        name = m.group(1)
    m = re.search(r'"content":"([\d.,]+[KMB]?)\s*(subscriber|abone)s?"', text, re.I)
    if m:
        subs = m.group(1)
    m = re.search(r'"content":"([\d.,]+[KMB]?)\s*(video)s?"', text, re.I)
    if m:
        videos = m.group(1)
    meta = _scrape_meta(text, username)
    ok(f"Kanal: {C.G}{name or meta.get('title') or username}{C.END}")
    raw(f"   Kullanici:   @{username}")
    if subs:
        raw(f"   Abone:       {subs}")
    if videos:
        raw(f"   Video:       {videos}")
    if meta.get("desc"):
        raw(f"   Aciklama:    {meta['desc'][:250]}")
    raw(f"   URL:         {url}")
    log("SOCIAL", f"youtube @{username}: {name or '?'}")
    return {"username": username, "name": name, "subs": subs}


def twitch_info(username):
    """Twitch kanal bilgisi (sayfa meta)."""
    title(f"TWITCH KANAL: {username}")
    url = f"https://www.twitch.tv/{username}"
    text, status, _, _ = core.http_get(url, timeout=15, headers=_META_HEADERS)
    if status != 200 or not text:
        err(f"Kanal alinamadi (HTTP {status}).")
        return None
    meta = _scrape_meta(text, username)
    ok(f"Kanal: {C.G}{meta.get('title') or username}{C.END}")
    raw(f"   Kullanici:   {username}")
    if meta.get("desc"):
        raw(f"   Aciklama:    {meta['desc'][:250]}")
    if meta.get("image"):
        raw(f"   Foto: {meta['image'][:120]}")
    raw(f"   URL:         {url}")
    live = re.search(r'"isLiveBroadcast"|"stream":\s*{', text)
    if live:
        raw("   Durum:       CANLI yayin olabilir")
    log("SOCIAL", f"twitch {username}: {meta.get('title') or '?'}")
    return meta


def steam_info(username):
    """Steam profil bilgisi (sayfa parse)."""
    title(f"STEAM PROFIL: {username}")
    url = f"https://steamcommunity.com/id/{username}"
    text, status, _, _ = core.http_get(url, timeout=15, headers=_META_HEADERS)
    if status != 200 or not text:
        err(f"Profil alinamadi (HTTP {status}).")
        return None
    meta = _scrape_meta(text, username)
    ok(f"Profil: {C.G}{meta.get('title') or username}{C.END}")
    if meta.get("desc"):
        raw(f"   Aciklama:    {meta['desc'][:250]}")
    if meta.get("image"):
        raw(f"   Foto: {meta['image'][:120]}")
    raw(f"   URL:         {url}")
    log("SOCIAL", f"steam {username}: {meta.get('title') or '?'}")
    return meta


def spotify_info(username):
    """Spotify kullanici bilgisi (sayfa parse)."""
    title(f"SPOTIFY KULLANICI: {username}")
    url = f"https://open.spotify.com/user/{username}"
    text, status, _, _ = core.http_get(url, timeout=15, headers=_META_HEADERS)
    if status != 200 or not text:
        err(f"Profil alinamadi (HTTP {status}).")
        return None
    meta = _scrape_meta(text, username)
    ok(f"Profil: {C.G}{meta.get('title') or username}{C.END}")
    if meta.get("desc"):
        raw(f"   Aciklama:    {meta['desc'][:250]}")
    raw(f"   URL:         {url}")
    log("SOCIAL", f"spotify {username}: {meta.get('title') or '?'}")
    return meta


def pinterest_info(username):
    """Pinterest profil bilgisi (sayfa parse)."""
    title(f"PINTEREST PROFIL: {username}")
    url = f"https://www.pinterest.com/{username}/"
    text, status, _, _ = core.http_get(url, timeout=15, headers=_META_HEADERS)
    if status != 200 or not text:
        err(f"Profil alinamadi (HTTP {status}).")
        return None
    meta = _scrape_meta(text, username)
    ok(f"Profil: {C.G}{meta.get('title') or username}{C.END}")
    if meta.get("desc"):
        raw(f"   Aciklama:    {meta['desc'][:250]}")
    if meta.get("image"):
        raw(f"   Foto: {meta['image'][:120]}")
    raw(f"   URL:         {url}")
    log("SOCIAL", f"pinterest {username}: {meta.get('title') or '?'}")
    return meta


# Genel "info" cagrisi
_SPECIAL_INFO = {
    "reddit": reddit_info, "telegram": telegram_info, "gitlab": gitlab_info,
    "bluesky": bluesky_info, "youtube": youtube_info, "twitch": twitch_info,
    "steam": steam_info, "spotify": spotify_info, "pinterest": pinterest_info,
}

def social_info(platform, username):
    """Platform bilgisi: ozel isleyici varsa onu, yoksa meta kazimasi."""
    key = normalize_platform(platform)
    if not key:
        err(f"Bilinmeyen platform: {platform}")
        return None
    username = username.strip().lstrip("@/")
    disp, tpl, _ = SOCIAL_PLATFORMS[key]
    if key in _SPECIAL_INFO:
        return _SPECIAL_INFO[key](username)
    # genel meta kazimasi
    title(f"{disp} PROFIL: {username}")
    log("SOCIAL", f"info {key} {username}")
    url = tpl.format(u=username)
    text, status, final_url, _ = core.http_get(url, timeout=15, headers=_META_HEADERS)
    if status not in (200, 301, 302, 303, 307, 308):
        err(f"Profil alinamadi (HTTP {status}).")
        return None
    meta = _scrape_meta(text, username)
    ok(f"Profil: {C.G}{meta.get('title') or username}{C.END}")
    if meta.get("desc"):
        raw(f"   Aciklama:    {meta['desc'][:250]}")
    if meta.get("image"):
        raw(f"   Foto: {meta['image'][:120]}")
    raw(f"   URL:         {final_url or url}")
    return meta


# ------------------------------------------------------------
# TOPLU TARAMA (tek kullanici adi -> tum platformlar)
# ------------------------------------------------------------
def social_bulk(username, platforms=None, threads=None):
    """Kullanici adini tum desteklenen platformlarda paralel ara."""
    if threads is None:
        threads = core.get_cfg("threads")
    username = username.strip().lstrip("@/")
    if not _username_ok(username):
        err("Gecersiz kullanici adi.")
        return None
    keys = [normalize_platform(p) for p in (platforms or SOCIAL_PLATFORMS)]
    keys = [k for k in keys if k]
    title(f"TOPLU SOSYAL TARAMA: {username} ({len(keys)} platform)")
    log("SOCIAL", f"bulk {username}: {len(keys)} platforms")

    def _one(key):
        disp, tpl, hit = SOCIAL_PLATFORMS[key]
        url = tpl.format(u=username)
        text, status, final_url, _ = core.http_get(url, timeout=15, headers=_META_HEADERS)
        if status in (0, 403, 429):
            return key, disp, url, None
        if key in _HEURISTIC:
            exists = _heuristic_exists(key, status, final_url, text, username)
        else:
            exists = (status == hit)
        return key, disp, url, exists

    found, missing, blocked = [], [], []
    with cf.ThreadPoolExecutor(max_workers=min(threads, 32)) as ex:
        futs = {ex.submit(_one, k): k for k in keys}
        for f in cf.as_completed(futs):
            try:
                key, disp, url, exists = f.result()
            except Exception:
                continue
            if exists is True:
                found.append((disp, url))
            elif exists is False:
                missing.append((disp, url))
            else:
                blocked.append((disp, url))

    if found:
        ok(f"{C.G}{len(found)} platformda BULUNDU:{C.END}")
        for disp, url in found:
            raw(f"   {C.G}[+] {disp:<12}{C.END} {url}")
    if missing:
        warn(f"{len(missing)} platformda bulunamadi:")
        for disp, url in missing:
            raw(f"   {C.D}[-] {disp:<12}{C.END} {url}")
    if blocked:
        warn(f"{len(blocked)} platform yanit vermedi (engel/rate-limit):")
        for disp, url in blocked:
            raw(f"   {C.Y}[?] {disp:<12}{C.END} {url}")
    raw()
    ok(f"Ozet: {len(found)} VAR / {len(missing)} YOK / {len(blocked)} ENGEL")
    log("SOCIAL", f"bulk {username}: found={len(found)} missing={len(missing)} blocked={len(blocked)}")
    return {"found": found, "missing": missing, "blocked": blocked}
