# -*- coding: utf-8 -*-
"""Maakit v3.0.0 - cok amacli MULTI-TOOL giris noktasi.
Calistirma: python -m maakit  |  python run.py  |  maakit <komut>"""
import sys

from . import __version__
from .core import C, err, info, ok, raw, save_report, warn

BORDER_TOP = "╔═══════════════════════════════════════════════════════════════╗"
BORDER_BOT = "╚═══════════════════════════════════════════════════════════════╝"
_BANNER_INNER = [
    "║                                                               ║",
    "║   ███╗   ███╗ █████╗  █████╗ ██╗  ██╗██╗████████╗             ║",
    "║   ████╗ ████║██╔══██╗██╔══██╗██║ ██╔╝██║╚══██╔══╝             ║",
    "║   ██╔████╔██║███████║███████║█████╔╝ ██║   ██║                ║",
    "║   ██║╚██╔╝██║██╔══██║██╔══██║██╔═██╗ ██║   ██║                ║",
    "║   ██║ ╚═╝ ██║██║  ██║██║  ██║██║  ██╗██║   ██║                ║",
    "║   ╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝   ╚═╝                ║",
    "║                                                               ║",
]
_TAGLINE = f"║   M U L T I - T O O L    v{__version__:<14}             ║"

MENU = """
{cyan}{b}01 | OSINT  (Kisi & Istihbarat){end}
  [ 1] Kullanici adi ara (87+ platform)
  [ 2] E-posta OSINT (MX, Gravatar, breach)
  [ 3] Telefon OSINT
  [ 4] IP adresi OSINT
  [ 5] Alan adi OSINT (DNS + WHOIS)
  [ 6] Subdomain kesfi (crt.sh + brute)
  [ 7] Kisa URL ac (unshorten)
  [ 8] Breach taramasi (eposta/kullanici)

{magenta}{b}02 | SOSYAL MEDYA  (20+ platform){end}
  [ 9] Instagram profil bilgisi        {d}(yildiz gerekli){end}
  [10] Instagram hesap kontrol          {d}(yildiz gerekli){end}
  [11] TikTok profil bilgisi            {d}(yildiz gerekli){end}
  [12] TikTok hesap kontrol             {d}(yildiz gerekli){end}
  [13] YouTube kanal bilgisi
  [14] X/Twitter profil bilgisi
  [15] Reddit profil (karma, tarih)
  [16] Telegram kanal (abone, bio)
  [17] Snapchat hesap kontrol
  [18] WhatsApp hesap kontrol
  [19] Pinterest profil
  [20] Twitch kanal bilgisi
  [21] Steam profil bilgisi
  [22] Spotify profil bilgisi
  [23] GitLab profil (API)
  [24] LinkedIn hesap kontrol
  [25] Facebook hesap kontrol
  [26] Threads hesap kontrol
  [27] Tumblr hesap kontrol
  [28] VK hesap kontrol
  [29] Bluesky profil (API)
  [30] SoundCloud hesap kontrol
  [31] Vimeo hesap kontrol
  [32] TOPLU TARAMA (kullanici -> 30+ platform)

{blue}{b}03 | RECON / KESIF{end}
  [33] Port tarama
  [34] Web kesif (header/teknoloji/robots)
  [35] Dizin fuzz
  [36] SSL/TLS bilgisi
  [37] DNS sorgu (A/MX/NS/TXT...)
  [38] MAC vendor (OUI sorgu)
  [39] HTTP basliklari

{green}{b}04 | TOOLS (ARACLAR){end}
  [40] Hash tanimla + lookup
  [41] Sifre uretici
  [42] Wordlist uretici
  [43] Decoder (b64/url/hex/rot13/b32/b58/bin)
  [44] Sifre pwned kontrolu
  [45] Sifre guc analizi (0-100)
  [46] Metin hash'le (MD5..SHA3, CRC32)

{red}{b}05 | DISCORD  (yildiz gerekli){end}
  [47] Token bilgisi (kendi hesabin)
  [48] Kullanici ara (ID ile)
  [49] Davet kodu analizi
  [50] Webhook bilgisi
  [51] Webhook mesaj gonder (username/avatar/tts)
  [52] Webhook sil
  [53] Bot kontrol
  [54] {b}⚡ URL SNIPER{end} (hizli kod avi -> webhook bildirim)
  [55] {b}🔁 URL SWAPPER{end} (webhook link degistirici)

{yellow}{b}06 | GITHUB{end}
  [56] Token / whoami
  [57] Kullanici bilgi
  [58] Repo bilgi
  [59] Star kontrol (yildizladin mi?)
  [60] Repo e-postalari
  [61] Organizasyon bilgi
  [62] Repo ara
  [63] Kullanici repolari

{white}{b}07 | SISTEM{end}
  [64] Teknik ayarlar (proxy/thread/timeout/delay)
  [65] Raporu kaydet
  [66] Cikis

{cyan}{b}Ipuclari:{end} 'menu' menuyu yeniler, 'exit' cikar. Teknik: --threads 32 --delay 0.1
""".format(
    cyan=C.CY, magenta=C.M, blue=C.B, green=C.G, red=C.R,
    yellow=C.Y, white=C.W, d=C.D, b=C.BOLD, end=C.END,
)
MENU_TEXT = MENU

STAR_REQUIRED = {"discord", "instagram", "tiktok"}


def show_banner():
    from .core import gradient
    lines = _BANNER_INNER + [_TAGLINE,
                             "║   OSINT • SOSYAL MEDYA • RECON • DISCORD • GITHUB • TEKNIK     ║",
                             "║   66 arac | sifir bagimlilik | Python 3.8+                     ║"]
    print(C.D + BORDER_TOP + C.END)
    print(gradient("\n".join(lines), [C.CY, C.B, C.M, C.R, C.Y, C.G]))
    print(C.D + BORDER_BOT + C.END)
    print()


def star_gate(category):
    """Star zorunlulugu: token iste, dogrula, yildiz kontrolu yap.
    Repo SAHIBI hesap otomatik gecer (owner bypass)."""
    from . import github
    if category not in STAR_REQUIRED:
        return True
    warn("BU KATEGORI ICIN STAR GEREKLIDIR!")
    raw(f"   Repo: {C.G}{github.REPO_URL}{C.END}")
    token = github.get_token()
    if not token:
        token = core_prompt_token()
        if not token:
            warn("Token girilmedi - secenekten cikildi.")
            return False
        github.set_token(token)
    me = github.gh_whoami(token, quiet=True)
    if not me:
        err("Token gecersiz veya erisim yok - secenekten cikildi.")
        return False
    ok(f"Giris: @{me.get('login')} ({me.get('name') or '-'})")
    if str(me.get("login", "")).lower() == github.OWNER.lower():
        ok(f"Repo sahibi @{me.get('login')} olarak dogrulandi - kategori ACIK!")
        return True
    starred = github.gh_check_star(token, login=me.get("login"), quiet=True)
    if starred is True:
        ok("Star kontrolu BASARILI - devam ediliyor!")
        return True
    warn("Bu repo yildizlanmamis. Lutfen once yildizla:")
    raw(f"   {C.G}{github.REPO_URL}{C.END}  (sag ustte Yildiz/Star butonu)")
    warn("Star verilmeden bu kategori kullanilamaz - secenekten cikildi.")
    return False


def core_prompt_token():
    from .core import prompt
    return prompt("GitHub token (ghp_ veya github_pat_)")


HELP_TEXT = """
{blue}KULLANIM:{end}
  maakit                                          -> interaktif menu
  maakit <komut> [hedef] [ekstra]                 -> dogrudan komut
  maakit --threads 32 --delay 0.1 <komut> ...     -> teknik bayraklar

{green}OSINT:{end}
  maakit user <kullanici>         Kullanici adi ara (87+ platform)
  maakit email <eposta>           E-posta OSINT
  maakit phone <telefon>          Telefon OSINT
  maakit ip <ip|host>             IP OSINT
  maakit domain <alanadi>         Alan adi OSINT (DNS + WHOIS)
  maakit subdomain <alanadi>      Subdomain kesfi
  maakit unshorten <url>          Kisa URL ac
  maakit breach <eposta|kullanici>  Breach taramasi

{magenta}SOSYAL MEDYA (20+ platform):{end}
  maakit bulk <kullanici>                        Tum platformlarda ara
  maakit social <platform> info <kullanici>      Profil bilgisi
  maakit social <platform> check <kullanici>     Hesap var mi?
  maakit insta info <kullanici>                  Instagram (yildiz)
  maakit tiktok info <kullanici>                 TikTok (yildiz)
  Platformlar: youtube twitter reddit telegram snapchat whatsapp pinterest
  twitch steam spotify gitlab linkedin facebook threads tumblr vk bluesky
  soundcloud vimeo medium deviantart dribbble behance flickr patreon keybase

{blue}RECON:{end}
  maakit ports <host> [22,80,443]    Port tarama
  maakit web <url>                   Web kesif
  maakit fuzz <url>                  Dizin fuzz
  maakit ssl <host> [port]           SSL/TLS bilgisi
  maakit dns <host> [MX]             DNS sorgu
  maakit mac <mac>                   MAC vendor
  maakit headers <url>               HTTP basliklari

{green}TOOLS:{end}
  maakit hashid <hash>               Hash tanimla + lookup
  maakit pwned <sifre>               Pwned kontrolu
  maakit passwd [uzunluk]            Sifre uretici
  maakit strength <sifre>            Sifre gucu
  maakit hashtext <metin>            Metin hash'le
  maakit wordlist <k1,k2> [cikti]    Wordlist uretici
  maakit decode <metin>              Decoder

{red}DISCORD (yildiz gerekli):{end}
  maakit discord token <token>
  maakit discord user <id> [token]
  maakit discord invite <kod>
  maakit discord webhook <url|id/token>
  maakit discord send <webhook> <mesaj> [--name Bot] [--avatar url] [--tts]
  maakit discord embed <webhook> <baslik> <aciklama> [--color 16711680]
  maakit discord delete <webhook>
  maakit discord bot <token>
  maakit discord sniper [webhook] <kaynak|desen> [--threads N] [--delay S]
        [--out dosya] [--silent]
        Kaynak: dosya yolu, virgullu kodlar veya desen (ornek: {{4}} veya maakit{{3}})
  maakit discord swap [webhook] <kaynak> [--mode invite|domain|any]
        [--find alanadi] [--replace url] [--out dosya]

{yellow}GITHUB:{end}
  maakit github whoami [token]
  maakit github user <kullanici>
  maakit github repo <sahip/repo>
  maakit github star [token]
  maakit github emails <sahip/repo>
  maakit github org <org>
  maakit github search <sorgu>
  maakit github repos <kullanici>

{white}DIGER:{end}
  maakit config                    Teknik ayarlari goster
  maakit config set <key> <deger>  Ayarlari degistir
  maakit save                      Raporu kaydet
  maakit version                   Surum bilgisi
  maakit help                      Bu yardim
""".format(
    blue=C.B, green=C.G, red=C.R, magenta=C.M,
    yellow=C.Y, white=C.W, end=C.END,
)


# ---------------- Teknik bayrak ayristirici ----------------
def _parse_global_flags(args):
    """--threads N, --delay S, --timeout N, --proxy URL, --json, --verbose"""
    from . import core as _c
    out = []
    i = 0
    while i < len(args):
        a = args[i]
        nxt = args[i + 1] if i + 1 < len(args) else None
        try:
            if a == "--threads" and nxt is not None:
                _c.set_cfg("threads", int(nxt)); i += 2; continue
            if a == "--delay" and nxt is not None:
                _c.set_cfg("delay", float(nxt)); i += 2; continue
            if a == "--timeout" and nxt is not None:
                _c.set_cfg("timeout", int(nxt)); i += 2; continue
            if a == "--proxy" and nxt is not None:
                _c.set_cfg("proxy", nxt); i += 2; continue
            if a == "--json":
                _c.set_cfg("output", "json"); i += 1; continue
            if a == "--verbose":
                _c.set_cfg("verbose", True); i += 1; continue
        except ValueError as e:
            err(f"Gecersiz deger {a}: {e}")
            i += 2 if nxt is not None else 1
            continue
        out.append(a)
        i += 1
    return out


def _token_arg(args, i):
    return args[i] if len(args) > i else None


# ---------------- CLI ----------------
def cli():
    args = _parse_global_flags(sys.argv[1:])
    if not args or args[0] in ("-h", "--help", "help"):
        show_banner()
        print(HELP_TEXT)
        return 0
    cmd = args[0].lower()
    target = args[1] if len(args) > 1 else None

    from . import osint, recon, tools

    if cmd in ("user", "username"):
        if not target: err("Kullanici adi gerekli."); return 1
        osint.username_search(target)
    elif cmd in ("email",):
        if not target: err("E-posta gerekli."); return 1
        osint.email_lookup(target)
    elif cmd in ("phone", "tel"):
        if not target: err("Telefon gerekli."); return 1
        osint.phone_lookup(target)
    elif cmd in ("ip",):
        if not target: err("IP/host gerekli."); return 1
        osint.ip_lookup(target)
    elif cmd in ("domain", "whois"):
        if not target: err("Alan adi gerekli."); return 1
        osint.domain_lookup(target)
    elif cmd in ("subdomain", "subs"):
        if not target: err("Alan adi gerekli."); return 1
        recon.subdomain_enum(target)
    elif cmd in ("unshorten", "unshort"):
        if not target: err("URL gerekli."); return 1
        osint.url_unshorten(target)
    elif cmd in ("breach", "breaches"):
        if not target: err("E-posta veya kullanici gerekli."); return 1
        osint.breach_lookup(target)
    elif cmd in ("ports", "port", "scan"):
        if not target: err("Host gerekli."); return 1
        if len(args) > 2:
            ports = [int(p) for p in args[2].split(",") if p.strip().isdigit()]
        else:
            ports = None
        recon.port_scan(target, ports=ports)
    elif cmd in ("web", "recon"):
        if not target: err("URL gerekli."); return 1
        recon.web_recon(target)
    elif cmd in ("fuzz", "dir"):
        if not target: err("URL gerekli."); return 1
        recon.dir_fuzz(target)
    elif cmd in ("ssl", "tls"):
        if not target: err("Host gerekli."); return 1
        port = int(args[2]) if len(args) > 2 and args[2].isdigit() else 443
        recon.ssl_info(target, port)
    elif cmd in ("dns",):
        if not target: err("Host gerekli."); return 1
        rd = args[2].upper() if len(args) > 2 else "A"
        recon.dns_query(target, rd)
    elif cmd in ("mac", "oui"):
        if not target: err("MAC adresi gerekli."); return 1
        recon.mac_vendor(target)
    elif cmd in ("headers", "hdr"):
        if not target: err("URL gerekli."); return 1
        recon.http_headers(target)
    elif cmd in ("hashid", "hash"):
        if not target: err("Hash gerekli."); return 1
        tools.hash_identify(target)
        tools.hash_lookup(target)
    elif cmd in ("pwned", "breachpwd"):
        if not target: err("Sifre gerekli."); return 1
        osint.pwned_password(target)
    elif cmd in ("passwd", "gen"):
        length = int(target) if target and target.isdigit() else 16
        tools.password_gen(length)
    elif cmd in ("strength", "guc"):
        if not target: err("Sifre gerekli."); return 1
        tools.password_strength(target)
    elif cmd in ("hashtext", "thash"):
        if not target: err("Metin gerekli."); return 1
        tools.text_hash(target)
    elif cmd in ("wordlist", "wl"):
        if not target: err("Anahtar kelimeler gerekli (k1,k2)."); return 1
        out = args[2] if len(args) > 2 else "wordlist.txt"
        tools.wordlist_gen(target, out=out)
    elif cmd in ("decode",):
        if not target: err("Metin gerekli."); return 1
        tools.decode_all(target)
    elif cmd in ("save", "report"):
        save_report()
    elif cmd in ("bulk", "social-all", "allsocial"):
        if not target: err("Kullanici adi gerekli."); return 1
        from . import social
        social.social_bulk(target)
    elif cmd in ("social", "soc"):
        return cli_social(args[1:])
    elif cmd == "github":
        return cli_github(args[1:])
    elif cmd == "discord":
        return cli_discord(args[1:])
    elif cmd == "insta":
        return cli_insta(args[1:])
    elif cmd == "tiktok":
        return cli_tiktok(args[1:])
    elif cmd == "config":
        return cli_config(args[1:])
    elif cmd in ("-v", "--version", "version"):
        print(f"Maakit v{__version__} (Multi-Tool)")
    else:
        err(f"Bilinmeyen komut: {cmd}  (maakit help yaz)")
        return 1
    return 0


def cli_config(a):
    from . import core as _c
    if not a:
        _c.show_cfg()
        return 0
    if a[0] in ("show", "goster"):
        _c.show_cfg()
    elif a[0] in ("set", "ayarla") and len(a) >= 3:
        try:
            if _c.set_cfg(a[1], a[2]):
                ok(f"{a[1]} = {_c.get_cfg(a[1])!r}")
            else:
                err(f"Bilinmeyen ayar: {a[1]} (secenekler: {', '.join(_c.CONFIG)})")
        except ValueError as e:
            err(str(e))
    else:
        err("Kullanim: maakit config [show] | config set <key> <deger>")
        return 1
    return 0


def cli_social(a):
    from . import social
    if not a or a[0] in ("-h", "--help", "help"):
        print("maakit social <platform> <info|check> <kullanici>")
        print("maakit bulk <kullanici>")
        print("Platformlar: " + ", ".join(social.platform_list()))
        return 0
    plat = a[0].lower()
    if len(a) < 3 or a[1].lower() not in ("info", "i", "check", "c"):
        err("Kullanim: maakit social <platform> <info|check> <kullanici>")
        return 1
    username = a[2]
    if a[1].lower() in ("check", "c"):
        social.social_check(plat, username)
    else:
        social.social_info(plat, username)
    return 0


def cli_github(a):
    from . import github
    if not a or a[0] in ("-h", "--help", "help"):
        print("maakit github <whoami|tokeninfo|user|repo|star|emails|org|search|repos> [args]")
        return 0
    sub = a[0].lower()
    arg1 = a[1] if len(a) > 1 else None
    if sub in ("whoami", "me"):
        github.gh_whoami(arg1)
    elif sub in ("tokeninfo", "tinfo"):
        github.gh_token_info(arg1)
    elif sub in ("user", "u"):
        if not arg1: err("Kullanici adi gerekli."); return 1
        github.gh_user_info(arg1)
    elif sub in ("repo", "r"):
        if not arg1: err("Repo (sahip/repo) gerekli."); return 1
        github.gh_repo_info(arg1)
    elif sub in ("star", "yildiz"):
        github.gh_check_star(arg1)
    elif sub in ("emails", "mail"):
        repo = arg1 or f"{github.OWNER}/{github.REPO}"
        github.gh_repo_emails(repo)
    elif sub in ("org", "o"):
        if not arg1: err("Org adi gerekli."); return 1
        github.gh_org_info(arg1)
    elif sub in ("search", "s"):
        if not arg1: err("Arama sorgusu gerekli."); return 1
        github.gh_search_repos(" ".join(a[1:]))
    elif sub in ("repos", "re"):
        if not arg1: err("Kullanici adi gerekli."); return 1
        github.gh_user_repos(arg1)
    else:
        err(f"Bilinmeyen github alt komutu: {sub}")
        return 1
    return 0


def _cli_flag(args, flag, default=None, cast=str):
    """--flag deger seklinde bayrak cek."""
    for i, a in enumerate(args[:-1]):
        if a == flag:
            try:
                return cast(args[i + 1])
            except Exception:
                return default
    return default


def cli_discord(a):
    from . import discord
    if not a or a[0] in ("-h", "--help", "help"):
        print("maakit discord <token|user|invite|webhook|send|embed|delete|bot|sniper|swap> [args]")
        return 0
    sub = a[0].lower()
    arg1 = a[1] if len(a) > 1 else None

    if sub in ("invite", "davet"):
        if not arg1: err("Davet kodu gerekli."); return 1
        discord.discord_invite_info(arg1)
        return 0
    if not star_gate("discord"):
        return 1

    if sub in ("token", "tok"):
        if not arg1: err("Discord token gerekli."); return 1
        discord.discord_token_info(arg1)
    elif sub in ("user", "u"):
        if not arg1: err("Kullanici ID gerekli."); return 1
        tok = a[2] if len(a) > 2 else None
        discord.discord_user_lookup(arg1, tok)
    elif sub in ("webhook", "wh"):
        if not arg1: err("Webhook URL/id-token gerekli."); return 1
        discord.discord_webhook_info(arg1)
    elif sub in ("send", "msg"):
        if len(a) < 3: err("Webhook + mesaj gerekli."); return 1
        name = _cli_flag(a, "--name")
        avatar = _cli_flag(a, "--avatar")
        tts = "--tts" in a
        discord.discord_webhook_send(arg1, " ".join(a[2:]), username=name,
                                     avatar_url=avatar, tts=tts)
    elif sub in ("embed", "eb"):
        if len(a) < 4: err("Webhook + baslik + aciklama gerekli."); return 1
        color = _cli_flag(a, "--color", 0x5865F2, int)
        discord.discord_webhook_send_embed(arg1, a[2], " ".join(a[3:]), color=color)
    elif sub in ("delete", "del"):
        if not arg1: err("Webhook URL/id-token gerekli."); return 1
        discord.discord_webhook_delete(arg1)
    elif sub in ("bot", "b"):
        if not arg1: err("Bot token gerekli."); return 1
        discord.discord_bot_check(arg1)
    elif sub in ("sniper", "snip"):
        return _cli_sniper(a[1:])
    elif sub in ("swap", "swapper"):
        return _cli_swapper(a[1:])
    else:
        err(f"Bilinmeyen discord alt komutu: {sub}")
        return 1
    return 0


def _cli_sniper(a):
    from . import discord
    webhook = None
    source = None
    rest = []
    i = 0
    while i < len(a):
        if a[i] in ("--threads", "--delay", "--out"):
            rest.append(a[i])
            if i + 1 < len(a):
                rest.append(a[i + 1])
                i += 2
                continue
        elif a[i] == "--silent":
            rest.append(a[i])
            i += 1
            continue
        else:
            if webhook is None and a[i].startswith("https://discord"):
                webhook = a[i]
            elif source is None:
                source = a[i]
        i += 1
    threads = _cli_flag(a, "--threads", None, int)
    delay = _cli_flag(a, "--delay", None, float)
    out = _cli_flag(a, "--out")
    silent = "--silent" in a
    if not source:
        err("Kaynak gerekli: dosya yolu, kodlar veya desen (ornek: {{4}} / maakit{{3}}).")
        return 1
    try:
        discord.discord_url_sniper(webhook=webhook, source=source,
                                   threads=threads, delay=delay, out=out,
                                   notify=not silent, verbose=not silent)
    except ValueError as e:
        err(str(e))
        return 1
    return 0


def _cli_swapper(a):
    from . import discord
    webhook = None
    source = None
    i = 0
    while i < len(a):
        if a[i] in ("--mode", "--find", "--replace", "--out", "--name"):
            i += 2
            continue
        if a[i] in ("--keep", "--no-keep"):
            i += 1
            continue
        if webhook is None and a[i].startswith("https://discord"):
            webhook = a[i]
        elif source is None:
            source = a[i]
        i += 1
    mode = _cli_flag(a, "--mode", "invite")
    find = _cli_flag(a, "--find")
    replace = _cli_flag(a, "--replace")
    out = _cli_flag(a, "--out")
    name = _cli_flag(a, "--name")
    keep = "--no-keep" not in a
    if not source:
        err("Kaynak gerekli: dosya yolu veya metin.")
        return 1
    try:
        discord.discord_url_swapper(webhook=webhook, source=source, mode=mode,
                                    find=find, replace=replace, out=out,
                                    username=name, keep_original=keep)
    except ValueError as e:
        err(str(e))
        return 1
    return 0


def cli_insta(a):
    from . import insta
    if not a or a[0] in ("-h", "--help", "help"):
        print("maakit insta <info|check> <kullanici>")
        return 0
    sub = a[0].lower()
    arg1 = a[1] if len(a) > 1 else None
    if not star_gate("instagram"):
        return 1
    if sub in ("info", "i", "profil"):
        if not arg1: err("Kullanici adi gerekli."); return 1
        insta.insta_user_info(arg1)
    elif sub in ("check", "c"):
        if not arg1: err("Kullanici adi gerekli."); return 1
        insta.insta_check(arg1)
    else:
        err(f"Bilinmeyen insta alt komutu: {sub}")
        return 1
    return 0


def cli_tiktok(a):
    from . import tiktok
    if not a or a[0] in ("-h", "--help", "help"):
        print("maakit tiktok <info|check> <kullanici>")
        return 0
    sub = a[0].lower()
    arg1 = a[1] if len(a) > 1 else None
    if not star_gate("tiktok"):
        return 1
    if sub in ("info", "i", "profil"):
        if not arg1: err("Kullanici adi gerekli."); return 1
        tiktok.tiktok_user_info(arg1)
    elif sub in ("check", "c"):
        if not arg1: err("Kullanici adi gerekli."); return 1
        tiktok.tiktok_check(arg1)
    else:
        err(f"Bilinmeyen tiktok alt komutu: {sub}")
        return 1
    return 0


def _hint():
    print(f"{C.D}Ipuclari: 'menu' = menuye don, 'exit' = cikis, 'config' = teknik ayarlar.{C.END}")


def _read(msg):
    try:
        return input(msg).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return "exit"


def _ask(msg, star=None, fn=None):
    """Girdi iste, istege bagli star kapisi, sonra fn(girdi) cagir."""
    v = _read(f"{C.B}{msg}{C.END} ")
    if not v or v == "exit":
        return
    if star and not star_gate(star):
        return
    try:
        fn(v)
    except KeyboardInterrupt:
        warn("Iptal edildi.")
    except Exception as e:
        err(f"Hata: {e}")


def _social_menu(key, check_only=False):
    from . import social
    u = _read(f"{C.B}Kullanici adi: {C.END}")
    if not u or u == "exit":
        return
    if check_only:
        social.social_check(key, u)
    else:
        social.social_info(key, u)


def config_menu():
    from . import core as _c
    while True:
        print()
        _c.show_cfg()
        print("""
  {b}1.{end} Timeout degistir    {b}2.{end} Threads degistir
  {b}3.{end} Delay degistir      {b}4.{end} Proxy ayarla (bos = kapat)
  {b}5.{end} Cikti formati       {b}6.{end} Verbose ac/kapat
  {b}7.{end} Geri don""".format(b=C.BOLD, end=C.END))
        ch = _read(f"{C.B}Secim [1-7]: {C.END}").strip()
        if ch in ("exit", "7", "q"):
            return
        try:
            if ch == "1":
                v = _read("Timeout (1-300 sn): ")
                if v and v != "exit": _c.set_cfg("timeout", int(v)); ok("Guncellendi.")
            elif ch == "2":
                v = _read("Threads (1-512): ")
                if v and v != "exit": _c.set_cfg("threads", int(v)); ok("Guncellendi.")
            elif ch == "3":
                v = _read("Delay (0-3600 sn): ")
                if v and v != "exit": _c.set_cfg("delay", float(v)); ok("Guncellendi.")
            elif ch == "4":
                v = _read("Proxy (http://ip:port, bos = kapat): ")
                if v == "exit": continue
                _c.set_cfg("proxy", v or None); ok("Guncellendi.")
            elif ch == "5":
                v = _read("Cikti (text/json): ")
                if v and v != "exit": _c.set_cfg("output", v); ok("Guncellendi.")
            elif ch == "6":
                v = _read("Verbose (acik/kapali): ")
                if v and v != "exit": _c.set_cfg("verbose", v); ok("Guncellendi.")
            else:
                err("Gecersiz secim.")
        except ValueError as e:
            err(str(e))


def menu():
    from . import osint, recon, tools
    from . import github, discord, insta, tiktok, social
    show_banner()
    print("Yeni surum v3.0.0! Star vererek bize destek ol:\n")
    while True:
        print(MENU_TEXT)
        choice = _read(f"{C.B}Seciminiz [1-66]: {C.END}").lower()
        if choice in ("exit", "q", "quit", "66"):
            ok(f"Gorusuruz! Maakit v{__version__}")
            break
        elif choice in ("menu", "m"):
            continue
        elif choice == "config":
            config_menu()
            continue
        if not (choice.isdigit() and 1 <= int(choice) <= 66):
            err("Gecersiz secim. 1-66 arasi bir deger girin.")
            continue
        c = int(choice)
        _hint()
        try:
            if c == 1:
                _ask("Kullanici adi", None, osint.username_search)
            elif c == 2:
                _ask("E-posta", None, osint.email_lookup)
            elif c == 3:
                _ask("Telefon", None, osint.phone_lookup)
            elif c == 4:
                _ask("IP / host", None, osint.ip_lookup)
            elif c == 5:
                _ask("Alan adi", None, osint.domain_lookup)
            elif c == 6:
                _ask("Alan adi", None, recon.subdomain_enum)
            elif c == 7:
                _ask("Kisa URL", None, osint.url_unshorten)
            elif c == 8:
                _ask("E-posta / kullanici", None, osint.breach_lookup)
            elif c == 9:
                _ask("Instagram kullanici adi", "instagram", insta.insta_user_info)
            elif c == 10:
                _ask("Instagram kullanici adi", "instagram", insta.insta_check)
            elif c == 11:
                _ask("TikTok kullanici adi", "tiktok", tiktok.tiktok_user_info)
            elif c == 12:
                _ask("TikTok kullanici adi", "tiktok", tiktok.tiktok_check)
            elif c == 13:
                _social_menu("youtube")
            elif c == 14:
                _social_menu("twitter")
            elif c == 15:
                _social_menu("reddit")
            elif c == 16:
                _social_menu("telegram")
            elif c == 17:
                _social_menu("snapchat", check_only=True)
            elif c == 18:
                _social_menu("whatsapp", check_only=True)
            elif c == 19:
                _social_menu("pinterest")
            elif c == 20:
                _social_menu("twitch")
            elif c == 21:
                _social_menu("steam")
            elif c == 22:
                _social_menu("spotify")
            elif c == 23:
                _social_menu("gitlab")
            elif c == 24:
                _social_menu("linkedin", check_only=True)
            elif c == 25:
                _social_menu("facebook", check_only=True)
            elif c == 26:
                _social_menu("threads", check_only=True)
            elif c == 27:
                _social_menu("tumblr", check_only=True)
            elif c == 28:
                _social_menu("vk", check_only=True)
            elif c == 29:
                _social_menu("bluesky")
            elif c == 30:
                _social_menu("soundcloud", check_only=True)
            elif c == 31:
                _social_menu("vimeo", check_only=True)
            elif c == 32:
                _ask("Kullanici adi", None, social.social_bulk)
            elif c == 33:
                h = _read(f"{C.B}Host: {C.END}")
                if not h or h == "exit": continue
                ps = _read(f"{C.B}Portlar (bos = yaygin 20): {C.END}")
                ports = [int(x) for x in ps.split(",") if x.strip().isdigit()] if ps else None
                recon.port_scan(h, ports=ports)
            elif c == 34:
                _ask("URL", None, recon.web_recon)
            elif c == 35:
                _ask("URL", None, recon.dir_fuzz)
            elif c == 36:
                h = _read(f"{C.B}Host: {C.END}")
                if not h or h == "exit": continue
                pp = _read(f"{C.B}Port (443): {C.END}") or "443"
                recon.ssl_info(h, int(pp) if pp.isdigit() else 443)
            elif c == 37:
                h = _read(f"{C.B}Host: {C.END}")
                if not h or h == "exit": continue
                rt = _read(f"{C.B}Kayit (A): {C.END}") or "A"
                recon.dns_query(h, rt.upper())
            elif c == 38:
                _ask("MAC adresi", None, recon.mac_vendor)
            elif c == 39:
                _ask("URL", None, recon.http_headers)
            elif c == 40:
                h = _read(f"{C.B}Hash: {C.END}")
                if h and h != "exit":
                    tools.hash_identify(h)
                    tools.hash_lookup(h)
            elif c == 41:
                tools.password_gen()
            elif c == 42:
                k = _read(f"{C.B}Anahtar kelimeler (virgulle): {C.END}")
                if k and k != "exit":
                    o = _read(f"{C.B}Cikti dosyasi (wordlist.txt): {C.END}") or "wordlist.txt"
                    tools.wordlist_gen(k, out=o)
            elif c == 43:
                _ask("Metin (b64/url/hex/rot13/b32/b58/bin)", None, tools.decode_all)
            elif c == 44:
                _ask("Sifre", None, osint.pwned_password)
            elif c == 45:
                _ask("Sifre", None, tools.password_strength)
            elif c == 46:
                _ask("Metin", None, tools.text_hash)
            elif c == 47:
                _ask("Discord token", "discord", discord.discord_token_info)
            elif c == 48:
                _ask("Kullanici ID", "discord", discord.discord_user_lookup)
            elif c == 49:
                _ask("Davet kodu", "discord", discord.discord_invite_info)
            elif c == 50:
                _ask("Webhook URL veya id/token", "discord", discord.discord_webhook_info)
            elif c == 51:
                _send_menu(discord)
            elif c == 52:
                _ask("Webhook URL veya id/token", "discord", discord.discord_webhook_delete)
            elif c == 53:
                _ask("Bot token", "discord", discord.discord_bot_check)
            elif c == 54:
                _sniper_menu(discord)
            elif c == 55:
                _swapper_menu(discord)
            elif c == 56:
                github.gh_whoami()
            elif c == 57:
                _ask("GitHub kullanici adi", None, github.gh_user_info)
            elif c == 58:
                _ask("Repo (sahip/repo)", None, github.gh_repo_info)
            elif c == 59:
                github.gh_check_star()
            elif c == 60:
                r = _read(f"{C.B}Repo (sahip/repo): {C.END}").strip() or f"{github.OWNER}/{github.REPO}"
                github.gh_repo_emails(r)
            elif c == 61:
                _ask("Org adi", None, github.gh_org_info)
            elif c == 62:
                _ask("Arama sorgusu", None, github.gh_search_repos)
            elif c == 63:
                _ask("Kullanici adi", None, github.gh_user_repos)
            elif c == 64:
                config_menu()
            elif c == 65:
                save_report()
            elif c == 66:
                ok(f"Gorusuruz! Maakit v{__version__}")
                break
        except KeyboardInterrupt:
            warn("Iptal edildi.")
        except Exception as e:
            err(f"Hata: {e}")


def _send_menu(discord):
    if not star_gate("discord"):
        return
    wh = _read(f"{C.B}Webhook URL veya id/token: {C.END}")
    if not wh or wh == "exit": return
    msg = _read(f"{C.B}Mesaj: {C.END}")
    if not msg or msg == "exit": return
    name = _read(f"{C.B}Webhook adi (bos = varsayilan): {C.END}")
    avatar = _read(f"{C.B}Avatar URL (bos = yok): {C.END}")
    tts = _read(f"{C.B}TTS (e/H): {C.END}").strip().lower() in ("e", "evet", "y")
    discord.discord_webhook_send(wh, msg, username=name or None,
                                 avatar_url=avatar or None, tts=tts)


def _sniper_menu(discord):
    if not star_gate("discord"):
        return
    wh = _read(f"{C.B}Webhook URL (bos = bildirimsiz): {C.END}")
    src = _read(f"{C.B}Kaynak (dosya / kodlar / desen orn. {{4}}): {C.END}")
    if not src or src == "exit": return
    th = _read(f"{C.B}Threads (bos = {core_get('threads')}): {C.END}")
    dl = _read(f"{C.B}Delay sn (bos = {core_get('delay')}): {C.END}")
    out = _read(f"{C.B}Cikti dosyasi (bos = yok): {C.END}")
    try:
        discord.discord_url_sniper(
            webhook=wh or None, source=src,
            threads=int(th) if th.isdigit() else None,
            delay=float(dl) if dl.replace(".", "", 1).isdigit() else None,
            out=out or None, notify=bool(wh))
    except ValueError as e:
        err(str(e))


def _swapper_menu(discord):
    if not star_gate("discord"):
        return
    wh = _read(f"{C.B}Webhook URL (bos = gonderme): {C.END}")
    src = _read(f"{C.B}Kaynak (dosya yolu veya metin): {C.END}")
    if not src or src == "exit": return
    mode = _read(f"{C.B}Mod (invite/domain/any, bos = invite): {C.END}") or "invite"
    find = None
    if mode == "domain":
        find = _read(f"{C.B}Alan adi (ornek: eski.site): {C.END}")
        if not find: return
    rep = _read(f"{C.B}Yeni URL: {C.END}")
    out = _read(f"{C.B}Cikti dosyasi (bos = yok): {C.END}")
    try:
        discord.discord_url_swapper(webhook=wh or None, source=src, mode=mode,
                                    find=find, replace=rep or None,
                                    out=out or None, send=bool(wh))
    except ValueError as e:
        err(str(e))


def core_get(key):
    from . import core
    return core.get_cfg(key)


def main():
    if len(sys.argv) > 1:
        return cli()
    return menu()


if __name__ == "__main__":
    sys.exit(main())
