#!/usr/bin/env python3
"""Telecharge les sources officielles XNU/Darwin et GNU et les range comme freebsd-src.
Usage : python3 importer.py DOSSIER_DEPOT DOSSIER_TELECHARGEMENTS"""
import hashlib, json, os, re, shutil, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

REPO, DL = map(os.path.abspath, sys.argv[1:3])
ARBRE = ["bin", "sbin", "usr.bin", "usr.sbin", "lib", "libexec", "sys", "include", "share",
         "stand", "contrib", "etc", "tools", "tests", "release"]
prov = []

def lis(url):
    return urllib.request.urlopen(url, timeout=120).read()

def sh(*a, **k):
    return subprocess.run(a, check=True, capture_output=True, **k).stdout

def charge(url, nom):
    f = os.path.join(DL, nom)
    if not os.path.exists(f):
        sh("curl", "-fsSL", "--retry", "20", "--retry-all-errors", "--retry-delay", "5", "-C", "-", "-o", f + ".part", url)
        os.rename(f + ".part", f)
    return f

def extrait(archive, dest):
    os.makedirs(dest)
    sh("tar", "-xf", archive, "-C", dest, "--strip-components=1")

def note(chemin, url, archive):
    with open(archive, "rb") as f:
        somme = hashlib.file_digest(f, "sha256").hexdigest()
    prov.append((chemin, url, somme))

# ---------- placement repris de FreeBSD (noms de dossiers seulement) ----------
def freebsd(d):
    j = sh("gh", "api", f"repos/freebsd/freebsd-src/contents/{d}")
    return {e["name"] for e in json.loads(j) if e["type"] == "dir"}
PLACES = {d: freebsd(d) for d in ("bin", "sbin", "usr.sbin", "libexec", "usr.bin")}

def place(cmd):
    for d in ("bin", "sbin", "usr.bin", "usr.sbin", "libexec"):
        if cmd in PLACES[d]:
            return d
    return "usr.bin"

# ---------- XNU / Darwin ----------
CMDS = ["file_cmds", "shell_cmds", "text_cmds", "system_cmds", "network_cmds", "basic_cmds",
        "adv_cmds", "developer_cmds", "doc_cmds", "misc_cmds", "mail_cmds", "patch_cmds",
        "remote_cmds", "diskdev_cmds", "bootstrap_cmds"]
APPLE = {"xnu": "sys", "Libc": "lib/libc", "Libm": "lib/msun", "Libinfo": "lib/libinfo",
    "Libsystem": "lib/libSystem", "libplatform": "lib/libplatform", "libpthread": "lib/libpthread",
    "libmalloc": "lib/libmalloc", "libdispatch": "lib/libdispatch", "libclosure": "lib/libclosure",
    "objc4": "lib/libobjc", "libutil": "lib/libutil", "libedit": "lib/libedit",
    "ncurses": "lib/ncurses", "libiconv": "lib/libiconv", "libresolv": "lib/libresolv",
    "Libnotify": "lib/libnotify", "removefile": "lib/libremovefile", "copyfile": "lib/libcopyfile",
    "libunwind": "lib/libunwind", "CommonCrypto": "lib/libcommoncrypto", "Csu": "lib/csu",
    "dyld": "libexec/dyld", "launchd": "sbin/launchd", "Libkvm": "lib/libkvm",
    "cctools": "contrib/cctools", "ld64": "contrib/ld64", "bash": "contrib/bash",
    "zsh": "contrib/zsh", "tcsh": "contrib/tcsh", "vim": "contrib/vim", "awk": "usr.bin/awk",
    "grep": "usr.bin/grep", "less": "contrib/less", "top": "usr.bin/top",
    "IOKitUser": "lib/IOKit", "IOStorageFamily": "sys-kexts/IOStorageFamily",
    "IOPCIFamily": "sys-kexts/IOPCIFamily", "IOHIDFamily": "sys-kexts/IOHIDFamily",
    "IONetworkingFamily": "sys-kexts/IONetworkingFamily", "hfs": "sys-kexts/hfs",
    "IOSerialFamily": "sys-kexts/IOSerialFamily", "IOGraphics": "sys-kexts/IOGraphics"}

def apple(nom):
    base = f"https://github.com/apple-oss-distributions/{nom}"
    tag = json.loads(sh("gh", "api", f"repos/apple-oss-distributions/{nom}/tags?per_page=1"))
    ref = tag[0]["name"] if tag else "main"
    url = f"{base}/archive/{ref}.tar.gz"
    return nom, url, charge(url, f"apple-{nom}-{ref}.tar.gz")

def importe_apple():
    R = os.path.join(REPO, "xnu")
    for d in ARBRE:
        os.makedirs(os.path.join(R, d), exist_ok=True)
    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(apple, CMDS + list(APPLE)))
    for nom, url, arc in res:
        if nom in APPLE:
            rel = APPLE[nom]
            if os.path.isdir(os.path.join(R, rel)) and os.listdir(os.path.join(R, rel)):
                rel = "contrib/" + nom          # deja pris par une commande d'un *_cmds
            d = os.path.join(R, rel)
            if os.path.isdir(d) and not os.listdir(d):
                os.rmdir(d)
            extrait(arc, d)
            note("xnu/" + rel, url, arc)
            continue
        tmp = os.path.join(R, "contrib", nom)
        extrait(arc, tmp)
        note(f"xnu/contrib/{nom} (commandes rangees dans bin, sbin, usr.*)", url, arc)
        for e in sorted(os.listdir(tmp)):
            src = os.path.join(tmp, e)
            if not os.path.isdir(src) or e.startswith(".") or e.endswith((".xcodeproj", ".xcconfig")) \
               or e in ("xcodescripts", "xcconfig", "tests", "Configurations", "configuration", "entitlements"):
                continue
            cmd = e.split(".")[0] if e.endswith(".tproj") else e
            dst = os.path.join(R, place(cmd), cmd)
            if not os.path.exists(dst):
                os.rename(src, dst)

# ---------- dossiers des *_cmds qui ne sont pas des commandes de usr.bin ----------
RANGEMENT = {"tests": ["GCoreFrameworkTests", "XCTests", "unit_tests"], "share": ["xcconfigs"],
    "tools": ["xscripts"], "lib": ["disklib", "network_cmds_lib", "mount_flags_dir"],
    "sbin": ["mount_devfs", "mount_fdesc", "newfs_fskit", "fsck_fskit", "ping6"],
    "libexec": ["telnetd", "kdumpd", "wordexp-helper"]}

def range_reste():
    R = os.path.join(REPO, "xnu")
    for dossier, noms in RANGEMENT.items():
        for n in noms:
            src = os.path.join(R, "usr.bin", n)
            dst = os.path.join(R, dossier, n)
            if os.path.isdir(src) and not os.path.exists(dst):
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                os.rename(src, dst)

# ---------- GNU ----------
def dernier(paquet, dossier=None):
    base = f"https://ftp.gnu.org/gnu/{dossier or paquet}/"
    page = lis(base).decode("utf-8", "replace")
    pat = rf'href="({re.escape(paquet)}-(\d+(?:\.\d+)*[a-z]?)\.tar\.(xz|lz|gz|bz2))"'
    def cle(m):
        v = m[1].rstrip("abcdefghijklmnopqrstuvwxyz")
        return [int(x) for x in v.split(".")], m[1], m[2] == "xz"
    trouves = re.findall(pat, page)
    if not trouves and paquet == "gcc":
        vs = re.findall(r'href="gcc-(\d+\.\d+\.\d+)/"', page)
        v = max(vs, key=lambda s: [int(x) for x in s.split(".")])
        return f"{base}gcc-{v}/gcc-{v}.tar.xz"
    if not trouves:
        raise SystemExit("introuvable : " + paquet)
    return base + max(trouves, key=cle)[0]

GNU = {"gnumach": "sys/gnumach", "hurd": "sys/hurd", "mig": "usr.bin/mig", "glibc": "lib/libc",
    "ncurses": "lib/ncurses", "readline": "lib/libreadline", "gmp": "lib/libgmp",
    "mpfr": "lib/libmpfr", "mpc": "lib/libmpc", "libiconv": "lib/libiconv",
    "gettext": "contrib/gettext", "grub": "stand/grub", "bash": "bin/bash", "grep": "usr.bin/grep",
    "sed": "usr.bin/sed", "gawk": "usr.bin/awk", "tar": "usr.bin/tar", "gzip": "usr.bin/gzip",
    "cpio": "usr.bin/cpio", "make": "usr.bin/make", "m4": "usr.bin/m4", "bison": "usr.bin/yacc",
    "patch": "usr.bin/patch", "less": "usr.bin/less", "which": "usr.bin/which", "nano": "usr.bin/nano",
    "ed": "bin/ed", "bc": "usr.bin/bc", "wget": "usr.bin/wget", "screen": "usr.bin/screen",
    "groff": "contrib/groff", "texinfo": "contrib/texinfo", "inetutils": "contrib/inetutils",
    "binutils": "contrib/binutils", "gcc": "contrib/gcc", "gdb": "contrib/gdb",
    "coreutils": "contrib/coreutils", "findutils": "contrib/findutils",
    "diffutils": "contrib/diffutils"}
AILLEURS = {"gnumach": "gnumach", "mig": "mig", "hurd": "hurd"}

def gnu(p):
    url = dernier(p)
    return p, url, charge(url, url.rsplit("/", 1)[1])

def eclate(R, paquet, sources, noms):
    """sort chaque commande de contrib/PAQUET vers bin ou usr.bin, un dossier par commande"""
    src = os.path.join(R, "contrib", paquet, sources)
    for cmd in sorted(noms, key=len, reverse=True):
        fichiers = [f for f in os.listdir(src)
                    if re.fullmatch(rf"{re.escape(cmd)}([.\-_].*)?\.[chyl]", f)]
        if not fichiers:
            continue
        dst = os.path.join(R, place(cmd), cmd)
        os.makedirs(dst, exist_ok=True)
        for f in fichiers:
            os.rename(os.path.join(src, f), os.path.join(dst, f))

def importe_gnu():
    R = os.path.join(REPO, "gnu")
    for d in ARBRE:
        os.makedirs(os.path.join(R, d), exist_ok=True)
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(gnu, GNU))
    for p, url, arc in res:
        d = os.path.join(R, GNU[p])
        if os.path.isdir(d) and not os.listdir(d):
            os.rmdir(d)
        extrait(arc, d)
        note("gnu/" + GNU[p], url, arc)
    man = os.path.join(R, "contrib/coreutils/man")
    eclate(R, "coreutils", "src", {f[:-2] for f in os.listdir(man) if f.endswith(".x")} | {"ls"})
    os.rename(os.path.join(R, "contrib/findutils/find"), os.path.join(R, "usr.bin/find"))
    eclate(R, "findutils", "xargs", ["xargs"])
    eclate(R, "diffutils", "src", ["cmp", "diff", "diff3", "sdiff"])

importe_apple()
range_reste()
importe_gnu()
with open(os.path.join(REPO, "PROVENANCE.md"), "w") as f:
    f.write("# Provenance\n\n| Dossier | Archive officielle | SHA-256 |\n|---|---|---|\n")
    for c, u, s in sorted(prov):
        f.write(f"| `{c}` | {u} | `{s}` |\n")
for t in ("xnu", "gnu"):
    for d in ARBRE:
        p = os.path.join(REPO, t, d)
        if os.path.isdir(p) and not os.listdir(p):
            os.rmdir(p)
