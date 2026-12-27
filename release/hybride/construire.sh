#!/bin/sh
# ISO DVD (UEFI) a deux consoles, GNU et XNU, a partir de l'ISO de la release
# hybride-lx-console-2026-12-24 (XNU-ISO-Menu-Releases, decompressee avec zstd -d).
# Usage : boot/construire.sh ISO_de_base.iso ISO_neuve.iso
# Besoin : x86_64-elf-gcc et binutils, mtools, e2fsprogs, python3.
set -eu
BASE=$1; NEUVE=$2; H=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d)
E2=${E2:-/usr/local/opt/e2fsprogs/sbin}
cp "$BASE" "$NEUVE"; O="$NEUVE@@102400"
mcopy -n -i "$O" ::ramdisk.img "$T/ramdisk.img"
"$E2/debugfs" -R "dump /etc/profile $T/profile" "$T/ramdisk.img" 2>/dev/null
# l'aiguillage passe avant le bureau et avant le passage dans bash
python3 -I - "$T/profile" "$H/aiguillage.sh" <<'P'
import sys
p, a = sys.argv[1:]
s = open(p).read(); rep = "# Demarrage automatique du bureau"
assert rep in s
s = "".join(l for l in s.splitlines(True) if not l.startswith("export PS1="))
open(p, "w").write(s.replace(rep, open(a).read() + rep, 1))
P
printf 'rm /etc/profile\nwrite %s /etc/profile\nsif /etc/profile mode 0100644\nsif /etc/profile uid 0\nsif /etc/profile gid 0\n' "$T/profile" > "$T/cmds"
"$E2/debugfs" -w -f "$T/cmds" "$T/ramdisk.img" >/dev/null 2>&1
"$E2/e2fsck" -fn "$T/ramdisk.img" >/dev/null
mcopy -o -i "$O" "$T/ramdisk.img" ::ramdisk.img
A=$(mtype -i "$O" ::EFI/BOOT/boot-arg1.txt)
printf '%s userland=gnu' "$A" > "$T/a1"; printf '%s userland=xnu' "$A" > "$T/a2"
printf '%s -x' "$A" > "$T/a3"; printf '%s serial=3' "$A" > "$T/a4"
for n in 1 2 3 4; do mcopy -o -i "$O" "$T/a$n" ::EFI/BOOT/boot-arg$n.txt; done
x86_64-elf-gcc -O2 -ffreestanding -fno-stack-protector -mno-red-zone -fshort-wchar -fPIE -fno-plt -fvisibility=hidden \
  -fno-asynchronous-unwind-tables -fno-builtin -mgeneral-regs-only -DVARIANT=1 -c "$H/menu.c" -o "$T/m.o"
x86_64-elf-ld -static -nostdlib -T "$H/l.ld" "$T/m.o" -o "$T/m.elf" 2>/dev/null
(cd "$T" && python3 -I "$H/pe.py" m.elf menu.efi)
mcopy -o -i "$O" "$T/menu.efi" ::EFI/BOOT/BOOTX64.EFI
rm -rf "$T"; echo CONSTRUCTION-OK
