# -*- coding: utf-8 -*-
"""github.py - GitHub OSINT: whoami, kullanici/repo bilgi, star kontrolu, e-posta, arama."""
import json
import os

from . import core
from .core import C, err, info, log, ok, raw, title, warn

API = "https://api.github.com"
OWNER = "muhammetatillaltan-official"
REPO = "maakit"
REPO_URL = f"https://github.com/{OWNER}/{REPO}"

_TOKEN = None  # oturum icinde token oklu


def set_token(token):
    global _TOKEN
    if token:
        _TOKEN = token.strip()
    return _TOKEN


def get_token():
    """MAAKIT_GITHUB_TOKEN ortam degiskeni veya oturum oklu."""
    if _TOKEN:
        return _TOKEN
    t = os.environ.get("MAAKIT_GITHUB_TOKEN", "").strip()
    if t:
        set_token(t)
    return _TOKEN or None


def gh_api(path, method="GET", token=None, per_page=None, page=None,
           accept=None, data=None):
    """GitHub REST API istegi. (json_or_text, status, rheaders) dondurur."""
    if not path.startswith("/"):
        path = "/" + path
    url = API + path
    params = []
    if per_page:
        params.append(f"per_page={per_page}")
    if page:
        params.append(f"page={page}")
    if params:
        url += "?" + "&".join(params)
    headers = {"Accept": accept or "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28"}
    tok = token or get_token()
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    text, status, _, rheaders = core.http_request(
        method, url, timeout=15, headers=headers, data=data)
    if status == 0:
        return None, 0, {}
    try:
        return json.loads(text) if text and text.strip() else None, status, rheaders
    except Exception:
        return text, status, rheaders


def gh_whoami(token=None, quiet=False):
    """Token ile kimlik bilgisi (GET /user)."""
    tok = token or get_token()
    if not tok:
        if not quiet:
            err("GitHub token gerekli (MAAKIT_GITHUB_TOKEN ortam degiskeni veya parametre).")
        return None
    j, status, _ = gh_api("/user", token=tok)
    if status != 200 or not isinstance(j, dict):
        if not quiet:
            err(f"Token gecersiz/engellendi (HTTP {status}).")
        return None
    if not quiet:
        title("GITHUB WHOAMI")
        raw(f"   Login:  {C.G}@{j.get('login')}{C.END}")
        raw(f"   ID:     {j.get('id')}")
        raw(f"   Ad:     {j.get('name') or '-'}")
        raw(f"   E-posta:{j.get('email') or '-'}")
        raw(f"   Bio:    {j.get('bio') or '-'}")
        raw(f"   Takipci:{j.get('followers')}  Takip: {j.get('following')}")
        raw(f"   Repo:   {j.get('public_repos')}")
        raw(f"   Olustu: {j.get('created_at')}")
        log("GITHUB", f"whoami: @{j.get('login')} id={j.get('id')}")
    return j


def gh_token_info(token=None):
    """Token hakkinda detay + kalan istek hakki."""
    tok = token or get_token()
    if not tok:
        err("GitHub token gerekli.")
        return None
    me = gh_whoami(tok)
    if not me:
        return None
    title("TOKEN BILGISI")
    raw(f"   Tur: {'fine-grained' if tok.startswith('github_pat_') else ('classic' if tok.startswith('ghp_') else 'bilinmiyor')}")
    raw(f"   Prefix: {tok[:14]}...")
    raw(f"   Uzunluk: {len(tok)} karakter")
    j, status, hdrs = gh_api("/user", token=tok)
    if status == 200:
        raw(f"   Kalan istek: {hdrs.get('x-ratelimit-remaining', '-')}/{hdrs.get('x-ratelimit-limit', '-')}")
        raw(f"   Reset: {hdrs.get('x-ratelimit-reset', '-')}")
        if hdrs.get("x-oauth-scopes"):
            raw(f"   Kapsamlar (scopes): {hdrs.get('x-oauth-scopes')}")
    return me


def gh_user_info(username):
    """Genel kullanici bilgisi (public)."""
    title(f"GITHUB KULLANICI: {username}")
    j, status, _ = gh_api(f"/users/{username}")
    if status != 200 or not isinstance(j, dict):
        err(f"Kullanici bulunamadi (HTTP {status}).")
        return None
    raw(f"   Login:    {C.G}@{j.get('login')}{C.END}")
    raw(f"   ID:       {j.get('id')}")
    raw(f"   Ad:       {j.get('name') or '-'}")
    raw(f"   Sirket:   {j.get('company') or '-'}")
    raw(f"   Blog:     {j.get('blog') or '-'}")
    raw(f"   Konum:    {j.get('location') or '-'}")
    raw(f"   E-posta:  {j.get('email') or '-'}")
    raw(f"   Bio:      {j.get('bio') or '-'}")
    raw(f"   Takipci:  {j.get('followers')}  Takip: {j.get('following')}")
    raw(f"   Repo:     {j.get('public_repos')}  Gists: {j.get('public_gists')}")
    raw(f"   Hesap:    {j.get('created_at')} (guncellenme: {j.get('updated_at')})")
    if j.get("hireable"):
        warn("   Durum: IS ARIYOR!")
    log("GITHUB", f"user info: @{username} followers={j.get('followers')}")
    return j


def gh_repo_info(repo):
    """Repo bilgisi + guvenlik notlari."""
    title(f"GITHUB REPO: {repo}")
    j, status, _ = gh_api(f"/repos/{repo}")
    if status != 200 or not isinstance(j, dict):
        err(f"Repo bulunamadi (HTTP {status}).")
        return None
    raw(f"   Ad:        {C.G}{j.get('full_name')}{C.END}")
    raw(f"   Aciklama:  {j.get('description') or '-'}")
    raw(f"   Yildiz:    {j.get('stargazers_count')}  Fork: {j.get('forks_count')}")
    raw(f"   Izleyen:   {j.get('subscribers_count')}  Acik sorun: {j.get('open_issues_count')}")
    raw(f"   Dil:       {j.get('language') or '-'}")
    raw(f"   Lisans:    {(j.get('license') or {}).get('spdx_id') or '-'}")
    raw(f"   Default:   {j.get('default_branch')}")
    raw(f"   Olustu:    {j.get('created_at')}  Guncel: {j.get('pushed_at')}")
    raw(f"   URL:       {j.get('html_url')}")
    raw(f"   Sahip:     {j.get('owner', {}).get('login')} (tur: {j.get('owner', {}).get('type')})")
    if j.get("fork"):
        warn("   Bu bir FORK.")
    if j.get("archived"):
        warn("   Arsivlenmis (archived) - bakimsiz!")
    if not j.get("has_issues"):
        info("   Issues kapali.")
    log("GITHUB", f"repo info: {repo} stars={j.get('stargazers_count')}")
    return j

# ------------------------------------------------------------
# STAR KONTROLU (3 katmanli)
# ------------------------------------------------------------
def gh_check_star(token=None, owner=OWNER, repo=REPO, login=None, quiet=False):
    """Kullanici repoyu yildizlamis mi? 3 katmanli dogrulama.

    1. /user/starred/{owner}/{repo}  (204 = yildizli)
    2. /user/starred sayfali listeleme (403 engelinde)
    3. /repos/.../stargazers sayfali (public fallback)
    """
    tok = token or get_token()
    if not tok:
        if not quiet:
            err("Star kontrolu icin GitHub token gerekli.")
        return None
    target = f"{owner}/{repo}"

    # Katman 1: dogrudan kontrol
    j, status, _ = gh_api(f"/user/starred/{owner}/{repo}", token=tok)
    if status == 204:
        if not quiet:
            ok(f"Yildiz DURUMU: {C.G}{target} yildizlanmis.{C.END}")
        log("GITHUB", f"star check {target}: YES (direct 204)")
        return True
    if status == 404:
        if not quiet:
            warn(f"Yildiz DURUMU: {target} yildizlanMAMIS (404).")
        log("GITHUB", f"star check {target}: NO (direct 404)")
        return False

    # Katman 2: /user/starred sayfali tarama
    info("Star listesi sayfalanarak taraniyor...")
    for page in range(1, 21):
        j2, s2, _ = gh_api("/user/starred", token=tok, per_page=100, page=page)
        if s2 != 200 or not isinstance(j2, list):
            break
        if not j2:
            break
        for r in j2:
            if isinstance(r, dict) and r.get("full_name") == target:
                if not quiet:
                    ok(f"Yildiz DURUMU: {C.G}{target} yildizlanmis.{C.END}")
                log("GITHUB", f"star check {target}: YES (paginated)")
                return True
    if status in (200, 304):
        if not quiet:
            warn(f"Yildiz DURUMU: {target} yildizlanmamis (liste tarandi).")
        log("GITHUB", f"star check {target}: NO (paginated)")
        return False

    # Katman 3: stargazers public listesi + login karsilastirma
    if not login:
        me = gh_whoami(tok, quiet=True)
        login = me.get("login") if me else None
    if login:
        info(f"Stargazers listesi taraniyor (login: @{login})...")
        for page in range(1, 21):
            j3, s3, _ = gh_api(f"/repos/{owner}/{repo}/stargazers", per_page=100,
                               page=page, accept="application/vnd.github.v3.star+json")
            if s3 != 200 or not isinstance(j3, list):
                break
            if not j3:
                break
            for st in j3:
                u = st.get("user", {}) if isinstance(st, dict) else {}
                if u.get("login") == login:
                    if not quiet:
                        ok(f"Yildiz DURUMU: {C.G}{target} yildizlanmis.{C.END}")
                    log("GITHUB", f"star check {target}: YES (stargazers)")
                    return True
        if not quiet:
            warn(f"Yildiz DURUMU: {target} yildizlanmamis (stargazers tarandi).")
        log("GITHUB", f"star check {target}: NO (stargazers)")
        return False

    if not quiet:
        err("Star durumu dogrulanamadi (API engellendi).")
    return None


# ------------------------------------------------------------
# REPO E-POSTALARI
# ------------------------------------------------------------
def gh_repo_emails(repo):
    """Commit yazarlarindan e-posta adresleri topla."""
    title(f"REPO E-POSTALARI: {repo}")
    emails = set()
    for page in (1, 2):
        j, status, _ = gh_api(f"/repos/{repo}/commits", per_page=100, page=page)
        if status != 200 or not isinstance(j, list):
            break
        for c in j:
            for who in (c.get("commit", {}).get("author", {}),
                        c.get("commit", {}).get("committer", {})):
                em = who.get("email")
                if em and "@" in em and "noreply" not in em:
                    emails.add(em)
    if not emails:
        try:
            j, status, _ = gh_api(f"/repos/{repo}/contributors", per_page=30)
            if status == 200 and isinstance(j, list):
                for c in j:
                    if c.get("email") and "@" in c["email"]:
                        emails.add(c["email"])
        except Exception:
            pass
    if not emails:
        warn("E-posta bulunamadi (noreply'ler atlandi).")
        return []
    ok(f"{len(emails)} benzersiz e-posta:")
    for e in sorted(emails):
        raw(f"   {C.G}{e}{C.END}")
    log("GITHUB", f"repo emails {repo}: {len(emails)}")
    return sorted(emails)


def gh_org_info(org):
    """Organizasyon bilgisi."""
    title(f"GITHUB ORG: {org}")
    j, status, _ = gh_api(f"/orgs/{org}")
    if status != 200 or not isinstance(j, dict):
        err(f"Organizasyon bulunamadi (HTTP {status}).")
        return None
    raw(f"   Ad:     {C.G}{j.get('name') or j.get('login')}{C.END}")
    raw(f"   Login:  @{j.get('login')}")
    raw(f"   Aciklama: {j.get('description') or '-'}")
    raw(f"   Konum:  {j.get('location') or '-'}")
    raw(f"   Blog:   {j.get('blog') or '-'}")
    raw(f"   E-posta:{j.get('email') or '-'}")
    raw(f"   Uye:    {j.get('public_members') or 'ozel'}")
    raw(f"   Repo:   {j.get('public_repos')}")
    raw(f"   Olustu: {j.get('created_at')}")
    return j


def gh_search_repos(query):
    """GitHub repo arama (public, limitsiz degil)."""
    title(f"GITHUB REPO ARAMA: {query}")
    import urllib.parse
    j, status, _ = gh_api("/search/repositories?q=" + urllib.parse.quote(query))
    if status != 200 or not isinstance(j, dict):
        err(f"Arama basarisiz (HTTP {status}).")
        return []
    items = j.get("items", [])
    ok(f"{j.get('total_count', 0)} sonuc - ilk {len(items)}:")
    for r in items[:15]:
        raw(f"   {C.G}{r.get('full_name'):<45}{C.END} "
            f"*{r.get('stargazers_count', 0):<6} {r.get('language') or '-'}")
        if r.get("description"):
            raw(f"       {r.get('description', '')[:90]}")
    log("GITHUB", f"search repos: {query} -> {j.get('total_count', 0)}")
    return items


def gh_user_repos(username):
    """Kullanicinin halka acik repolari."""
    title(f"GITHUB REPOLARI: {username}")
    j, status, _ = gh_api(f"/users/{username}/repos", per_page=100,
                          accept="application/vnd.github+json")
    if status != 200 or not isinstance(j, list):
        err(f"Repo listesi alinamadi (HTTP {status}).")
        return []
    ok(f"{len(j)} public repo:")
    for r in sorted(j, key=lambda x: x.get("stargazers_count", 0), reverse=True):
        raw(f"   {C.G}{r.get('name'):<35}{C.END} "
            f"*{r.get('stargazers_count', 0):<5} "
            f"{r.get('language') or '-':<12} "
            f"{(r.get('description') or '')[:50]}")
    log("GITHUB", f"user repos {username}: {len(j)}")
    return j
