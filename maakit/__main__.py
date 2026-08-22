# -*- coding: utf-8 -*-
"""Maakit giris noktasi. Calistirma: python -m maakit  |  python run.py"""
import sys

from . import __version__
from .core import C, err, info, ok, raw, save_report, warn

BANNER = r"""
============================================================
    M   M   AAA    AAA    K   K   III   TTTTT
    MM MM  A   A  A   A   K  K     I      T
    M M M  AAAAA  AAAAA   KK       I      T
    M   M  A   A  A   A   K  K     I      T
    M   M  A   A  A   A   K   K   III     T
------------------------------------------------------------
    v%s - OSINT odakli cok amacli kesif & guvenlik araci
    8 kategori / 40 arac | discord/insta/tiktok STAR GEREKLI
============================================================
""" % __version__

MENU = """
{cyan}=================== MAAKIT MENU ==================={end}
{green} OSINT{end}
  1.  Kullanici adi ara (87+ platform)
  2.  E-posta OSINT (MX, Gravatar, breach)
  3.  Telefon OSINT
  4.  IP adresi OSINT
  5.  Alan adi OSINT (DNS + WHOIS)
  6.  Subdomain kesfi (crt.sh + brute)
  7.  Kisa URL ac (unshorten)
{cyan}--------------------------------------------------{end}
{green} RECON / TARAMA{end}
  8.  Port tarama
  9.  Web kesif (header/teknoloji/robots)
 10.  Dizin fuzz
 11.  SSL/TLS bilgisi
 12.  DNS sorgu (A/MX/NS/TXT...)
 13.  MAC vendor (OUI sorgu)
{cyan}--------------------------------------------------{end}
{green} TOOLS{end}
 14.  Hash tanimla + lookup
 15.  Sifre uretici
 16.  Wordlist uretici
 17.  Decoder (b64/url/hex/rot13/b32/b58/bin)
 18.  Sifre pwned kontrolu
 19.  Sifre guc analizi (0-100)
 20.  Metin hash'le (MD5..SHA3, CRC32)
{cyan}--------------------------------------------------{end}
{red} DISCORD (STAR GEREKLI){end}
 21.  Token bilgisi (kendi hesabin)
 22.  Kullanici ara (ID ile)
 23.  Davet kodu analizi
 24.  Webhook bilgisi
 25.  Webhook mesaj gonder
 26.  Bot kontrol
{cyan}--------------------------------------------------{end}
{red} INSTAGRAM (STAR GEREKLI){end}
 27.  Profil bilgisi
 28.  Hesap kontrol
{cyan}--------------------------------------------------{end}
{red} TIKTOK (STAR GEREKLI){end}
 29.  Profil bilgisi
 30.  Hesap kontrol
{cyan}--------------------------------------------------{end}
{green} GITHUB{end}
 31.  Token / whoami
 32.  Kullanici bilgi
 33.  Repo bilgi
 34.  Star kontrol (yildizladin mi?)
 35.  Repo e-postalari
 36.  Organizasyon bilgi
 37.  Repo ara
 38.  Kullanici repolari
{cyan}--------------------------------------------------{end}
 39.  Raporu kaydet
 40.  Cikis
{cyan}=================================================={end}
""".format(cyan=C.C, green=C.G, red=C.R, end=C.END)
MENU_TEXT = MENU

STAR_REQUIRED = {"discord", "instagram", "tiktok"}


def show_banner():
    print(C.M + BANNER + C.END)


def star_gate(category):
    """Star zorunlulugu: token iste, dogrula, yildiz kontrolu yap."""
    from . import github
    warn("BU KATEGORI ICIN STAR GEREKLIDIR!")
    raw(f"   Repo: {C.G}{github.REPO_URL}{C.END}")
    raw(f"   Devam icin bu repoyu yildizlamis bir GitHub hesabi lazim.")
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


def star_wrap(category, fn):
    """Star kapisindan gecerse fn() calistir."""
    if star_gate(category):
        fn()

HELP_TEXT = """
{blue}KULLANIM:{end}
  maakit                                  -> interaktif menu
  maakit <komut> [hedef] [ekstra]         -> dogrudan komut

{green}OSINT / RECON / TOOLS:{end}
  maakit user <kullanici>                 Kullanici adi ara (87+ platform)
  maakit email <eposta>                   E-posta OSINT
  maakit phone <telefon>                  Telefon OSINT
  maakit ip <ip|host>                     IP OSINT
  maakit domain <alanadi>                 Alan adi OSINT (DNS + WHOIS)
  maakit subdomain <alanadi>              Subdomain kesfi
  maakit unshorten <url>                  Kisa URL ac
  maakit ports <host> [port,port]         Port tarama
  maakit web <url>                        Web kesif
  maakit fuzz <url>                       Dizin fuzz
  maakit ssl <host> [port]                SSL/TLS bilgisi
  maakit dns <host> [A|MX|NS|TXT|...]     DNS sorgu
  maakit mac <mac-adresi>                 MAC vendor
  maakit headers <url>                    HTTP basliklari
  maakit hashid <hash>                    Hash tanimla + lookup
  maakit pwned <sifre>                    Sifre ihlal kontrolu
  maakit passwd [uzunluk]                 Sifre uretici
  maakit strength <sifre>                 Sifre guc analizi
  maakit hashtext <metin>                 Metin hash'le
  maakit wordlist <k1,k2> [cikti.txt]     Wordlist uretici
  maakit decode <metin>                   Decoder

{red}STAR GEREKLI KATEGORILER (yildiz + token):{end}
  maakit discord token <token>
  maakit discord user <id> [token]
  maakit discord invite <kod>
  maakit discord webhook <url|id/token>
  maakit discord send <url|id/token> <mesaj>
  maakit discord bot <token>
  maakit insta info <kullanici>
  maakit insta check <kullanici>
  maakit tiktok info <kullanici>
  maakit tiktok check <kullanici>

{green}GITHUB:{end}
  maakit github whoami [token]
  maakit github tokeninfo [token]
  maakit github user <kullanici>
  maakit github repo <sahip/repo>
  maakit github star [token]
  maakit github emails <sahip/repo>
  maakit github org <org>
  maakit github search <sorgu>
  maakit github repos <kullanici>

{green}DIGER:{end}
  maakit save                            Raporu kaydet
  maakit version                         Surum bilgisi
  maakit help                            Bu yardim
""".format(blue=C.B, green=C.G, red=C.R, end=C.END)


def _token_arg(args, i):
    return args[i] if len(args) > i else None


def cli():
    args = sys.argv[1:]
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
    elif cmd == "github":
        return cli_github(args[1:])
    elif cmd == "discord":
        return cli_discord(args[1:])
    elif cmd == "insta":
        return cli_insta(args[1:])
    elif cmd == "tiktok":
        return cli_tiktok(args[1:])
    elif cmd in ("-v", "--version", "version"):
        print(f"Maakit v{__version__}")
    else:
        err(f"Bilinmeyen komut: {cmd}  (maakit help yaz)")
        return 1
    return 0

def cli_github(a):
    from . import github
    if not a or a[0] in ("-h", "--help", "help"):
        print("maakit github <whoami|tokeninfo|user|repo|star|emails|org|search|repos> [args]")
        return 0
    sub = a[0].lower()
    arg1 = a[1] if len(a) > 1 else None
    arg2 = a[2] if len(a) > 2 else None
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


def cli_discord(a):
    from . import discord
    if not a or a[0] in ("-h", "--help", "help"):
        print("maakit discord <token|user|invite|webhook|send|bot> [args]")
        return 0
    sub = a[0].lower()
    arg1 = a[1] if len(a) > 1 else None
    if sub in ("invite", "davet"):
        if not arg1: err("Davet kodu gerekli."); return 1
        return 0 if discord.discord_invite_info(arg1) is not None or True else 1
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
        discord.discord_webhook_send(arg1, " ".join(a[2:]))
    elif sub in ("bot", "b"):
        if not arg1: err("Bot token gerekli."); return 1
        discord.discord_bot_check(arg1)
    else:
        err(f"Bilinmeyen discord alt komutu: {sub}")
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
    print(f"{C.D}Ipuclari: 'menu' = menuye don, 'exit' = cikis.{C.END}")


def _read(msg):
    try:
        return input(msg).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return "exit"


def menu():
    from . import osint, recon, tools
    from . import github, discord, insta, tiktok
    show_banner()
    print("Yeni bir surum yayinlandi! Star vererek bize destek ol:\n")
    while True:
        print(MENU_TEXT)
        choice = _read(f"{C.B}Seciminiz [1-40]: {C.END}").lower()
        if choice in ("exit", "q", "quit", "40"):
            ok(f"Gorusuruz! Maakit v{__version__}")
            break
        elif choice in ("menu", "m"):
            continue
        if not (choice.isdigit() and 1 <= int(choice) <= 39):
            err("Gecersiz secim. 1-40 arasi bir deger girin.")
            continue
        c = int(choice)
        _hint()
        if c == 1:
            u = _read("Kullanici adi: ")
            if u and u != "exit": osint.username_search(u)
        elif c == 2:
            e = _read("E-posta: ")
            if e and e != "exit": osint.email_lookup(e)
        elif c == 3:
            p = _read("Telefon: ")
            if p and p != "exit": osint.phone_lookup(p)
        elif c == 4:
            ip = _read("IP / host: ")
            if ip and ip != "exit": osint.ip_lookup(ip)
        elif c == 5:
            d = _read("Alan adi: ")
            if d and d != "exit": osint.domain_lookup(d)
        elif c == 6:
            d = _read("Alan adi: ")
            if d and d != "exit": recon.subdomain_enum(d)
        elif c == 7:
            u = _read("Kisa URL: ")
            if u and u != "exit": osint.url_unshorten(u)
        elif c == 8:
            h = _read("Host: ")
            if not h or h == "exit": continue
            ps = _read("Portlar (bos = yaygin 20): ")
            ports = [int(x) for x in ps.split(",") if x.strip().isdigit()] if ps else None
            recon.port_scan(h, ports=ports)
        elif c == 9:
            u = _read("URL: ")
            if u and u != "exit": recon.web_recon(u)
        elif c == 10:
            u = _read("URL: ")
            if u and u != "exit": recon.dir_fuzz(u)
        elif c == 11:
            h = _read("Host: ")
            if not h or h == "exit": continue
            pp = _read("Port (443): ") or "443"
            recon.ssl_info(h, int(pp) if pp.isdigit() else 443)
        elif c == 12:
            h = _read("Host: ")
            if not h or h == "exit": continue
            rt = _read("Kayit (A): ") or "A"
            recon.dns_query(h, rt.upper())
        elif c == 13:
            m = _read("MAC adresi: ")
            if m and m != "exit": recon.mac_vendor(m)
        elif c == 14:
            h = _read("Hash: ")
            if h and h != "exit":
                tools.hash_identify(h)
                tools.hash_lookup(h)
        elif c == 15:
            tools.password_gen()
        elif c == 16:
            k = _read("Anahtar kelimeler (virgulle): ")
            if k and k != "exit":
                o = _read("Cikti dosyasi (wordlist.txt): ") or "wordlist.txt"
                tools.wordlist_gen(k, out=o)
        elif c == 17:
            t = _read("Metin (base64/url/hex/rot13/base32/base58/binary): ")
            if t and t != "exit": tools.decode_all(t)
        elif c == 18:
            s = _read("Sifre: ")
            if s and s != "exit": osint.pwned_password(s)
        elif c == 19:
            s = _read("Sifre: ")
            if s and s != "exit": tools.password_strength(s)
        elif c == 20:
            t = _read("Metin: ")
            if t and t != "exit": tools.text_hash(t)
        elif c == 21:
            if not star_gate("discord"): continue
            t = _read("Discord token: ")
            if t and t != "exit": discord.discord_token_info(t)
        elif c == 22:
            if not star_gate("discord"): continue
            uid = _read("Kullanici ID: ")
            if uid and uid != "exit": discord.discord_user_lookup(uid)
        elif c == 23:
            if not star_gate("discord"): continue
            ic = _read("Davet kodu: ")
            if ic and ic != "exit": discord.discord_invite_info(ic)
        elif c == 24:
            if not star_gate("discord"): continue
            wh = _read("Webhook URL veya id/token: ")
            if wh and wh != "exit": discord.discord_webhook_info(wh)
        elif c == 25:
            if not star_gate("discord"): continue
            wh = _read("Webhook URL veya id/token: ")
            if not wh or wh == "exit": continue
            msg = _read("Mesaj: ")
            if msg and msg != "exit": discord.discord_webhook_send(wh, msg)
        elif c == 26:
            if not star_gate("discord"): continue
            bt = _read("Bot token: ")
            if bt and bt != "exit": discord.discord_bot_check(bt)
        elif c == 27:
            if not star_gate("instagram"): continue
            ig = _read("Instagram kullanici adi: ")
            if ig and ig != "exit": insta.insta_user_info(ig)
        elif c == 28:
            if not star_gate("instagram"): continue
            ig = _read("Instagram kullanici adi: ")
            if ig and ig != "exit": insta.insta_check(ig)
        elif c == 29:
            if not star_gate("tiktok"): continue
            tk = _read("TikTok kullanici adi: ")
            if tk and tk != "exit": tiktok.tiktok_user_info(tk)
        elif c == 30:
            if not star_gate("tiktok"): continue
            tk = _read("TikTok kullanici adi: ")
            if tk and tk != "exit": tiktok.tiktok_check(tk)
        elif c == 31:
            github.gh_whoami()
        elif c == 32:
            github.gh_user_info(_read("GitHub kullanici adi: ").strip() or None)
        elif c == 33:
            github.gh_repo_info(_read("Repo (sahip/repo): ").strip() or None)
        elif c == 34:
            github.gh_check_star()
        elif c == 35:
            r = _read("Repo (sahip/repo): ").strip() or f"{github.OWNER}/{github.REPO}"
            github.gh_repo_emails(r)
        elif c == 36:
            o = _read("Org adi: ")
            if o and o != "exit": github.gh_org_info(o)
        elif c == 37:
            q = _read("Arama sorgusu: ")
            if q and q != "exit": github.gh_search_repos(q)
        elif c == 38:
            r = _read("Kullanici adi: ")
            if r and r != "exit": github.gh_user_repos(r)
        elif c == 39:
            save_report()
        elif c == 40:
            ok(f"Gorusuruz! Maakit v{__version__}")
            break
def main():
    if len(sys.argv) > 1:
        return cli()
    return menu()


if __name__ == "__main__":
    sys.exit(main())
