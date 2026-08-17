# -*- coding: utf-8 -*-
"""Maakit giris noktasi. Calistirma: python -m maakit  |  python run.py"""
import sys

from . import __version__
from .core import C, err, info, ok, raw, save_report, warn, banner as c_banner

BANNER = r"""
============================================================
   ███╗   ███╗ █████╗  █████╗ ██╗  ██╗██╗████████╗
   ████╗ ████║██╔══██╗██╔══██╗██║ ██╔╝██║╚══██╔══╝
   ██╔████╔██║███████║███████║█████╔╝ ██║   ██║
   ██║╚██╔╝██║██╔══██║██╔══██║██╔═██╗ ██║   ██║
   ██║ ╚═╝ ██║██║  ██║██║  ██║██║  ██╗██║   ██║
   ╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝   ╚═╝   v%s
   [ OSINT odakli cok amacli kesif & guvenlik araci ]
============================================================
""" % __version__

MENU = """
{cyan}=================== MAAKIT MENU ==================={end}
{green} OSINT{end}
  1. Kullanici adi ara (60+ platform)
  2. E-posta OSINT (MX, Gravatar, breach)
  3. Telefon OSINT
  4. IP adresi OSINT
  5. Alan adi OSINT (DNS + WHOIS)
  6. Subdomain kesfi (crt.sh + brute)
{cyan}--------------------------------------------------{end}
{green} RECON / TARAMA{end}
  7. Port tarama
  8. Web kesif (header/teknoloji/robots)
  9. Dizin fuzz
{cyan}--------------------------------------------------{end}
{green} TOOLS{end}
 10. Hash tanimla + lookup
 11. Sifre uretici
 12. Wordlist uretici
 13. Decoder (base64/url/hex/html)
 14. Sifre pwned kontrolu (PwnedPasswords)
{cyan}--------------------------------------------------{end}
 15. Raporu kaydet
 16. Cikis
{cyan}=================================================={end}
""".format(cyan=C.C, green=C.G, end=C.END)

def show_banner():
    print(C.M + BANNER + C.END)

def cli():
    """Komut satiri modu: maakit <modul> <hedef> [ekstra]"""
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help", "help"):
        show_banner()
        print(__doc__)
        print(C.BOLD + "KULLANIM:" + C.END)
        print("  python -m maakit                      -> interaktif menu")
        print("  python -m maakit user <kullanici>")
        print("  python -m maakit email <eposta>")
        print("  python -m maakit phone <tel>")
        print("  python -m maakit ip <ip|host>")
        print("  python -m maakit domain <alanadi>")
        print("  python -m maakit subdomain <alanadi>")
        print("  python -m maakit ports <host> [port,port]")
        print("  python -m maakit web <url>")
        print("  python -m maakit fuzz <url>")
        print("  python -m maakit hashid <hash>")
        print("  python -m maakit pwned <sifre>")
        print("  python -m maakit passwd [uzunluk]")
        print("  python -m maakit wordlist <k1,k2,...> [cikti.txt]")
        print("  python -m maakit decode <metin>")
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
    elif cmd in ("wordlist", "wl"):
        if not target: err("Anahtar kelimeler gerekli (k1,k2)."); return 1
        out = args[2] if len(args) > 2 else "wordlist.txt"
        tools.wordlist_gen(target, out=out)
    elif cmd in ("decode",):
        if not target: err("Metin gerekli."); return 1
        tools.decode_all(target)
    elif cmd in ("save", "report"):
        save_report()
    elif cmd in ("-v", "--version", "version"):
        print(f"Maakit v{__version__}")
    else:
        err(f"Bilinmeyen komut: {cmd}  (maakit help yaz)")
        return 1
    return 0

def menu():
    show_banner()
    from . import osint, recon, tools
    print(MENU)
    while True:
        try:
            choice = input(C.C + "maakit> " + C.END).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            ok("Gorusuruz!")
            break
        if not choice:
            continue
        if choice == "16":
            ok("Gorusuruz!")
            break
        if choice == "15":
            save_report()
            continue
        try:
            if choice == "1":
                t = input("Kullanici adi: ").strip()
                if t: osint.username_search(t)
            elif choice == "2":
                t = input("E-posta: ").strip()
                if t: osint.email_lookup(t)
            elif choice == "3":
                t = input("Telefon: ").strip()
                if t: osint.phone_lookup(t)
            elif choice == "4":
                t = input("IP/Host: ").strip()
                if t: osint.ip_lookup(t)
            elif choice == "5":
                t = input("Alan adi: ").strip()
                if t: osint.domain_lookup(t)
            elif choice == "6":
                t = input("Alan adi: ").strip()
                if t: recon.subdomain_enum(t)
            elif choice == "7":
                t = input("Host: ").strip()
                p = input("Portlar (bos=bilesik liste, orn 80,443): ").strip()
                ports = [int(x) for x in p.split(",") if x.strip().isdigit()] or None
                if t: recon.port_scan(t, ports=ports)
            elif choice == "8":
                t = input("URL: ").strip()
                if t: recon.web_recon(t)
            elif choice == "9":
                t = input("URL: ").strip()
                if t: recon.dir_fuzz(t)
            elif choice == "10":
                t = input("Hash: ").strip()
                if t:
                    tools.hash_identify(t)
                    tools.hash_lookup(t)
            elif choice == "11":
                l = input("Uzunluk (bos=16): ").strip()
                tools.password_gen(int(l) if l.isdigit() else 16)
            elif choice == "12":
                k = input("Anahtar kelimeler (virgullu): ").strip()
                o = input("Cikti dosyasi (bos=wordlist.txt): ").strip() or "wordlist.txt"
                if k: tools.wordlist_gen(k, out=o)
            elif choice == "13":
                t = input("Metin: ").strip()
                if t: tools.decode_all(t)
            elif choice == "14":
                t = input("Sifre: ").strip()
                if t: osint.pwned_password(t)
            else:
                warn("Gecersiz secim (1-16).")
        except KeyboardInterrupt:
            print()
            warn("Iptal edildi.")
        except Exception as e:
            err(f"Hata: {e}")

def main():
    if len(sys.argv) > 1:
        sys.exit(cli())
    menu()

if __name__ == "__main__":
    main()
