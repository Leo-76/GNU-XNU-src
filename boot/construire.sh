#!/bin/sh
# Construit build/gnu-xnu.iso (CD ou DVD, BIOS) : vrai GNU Mach et noyau d'apprentissage facon XNU.
# Il faut Docker et x86_64-elf-gcc (ou gcc sous Linux, avec CROSS=).
set -eu
cd "$(dirname "$0")/.."
mkdir -p build/cd/boot/grub
make -s -C xnu/sys/hybride ${CROSS+CROSS=$CROSS}
docker run --rm --platform linux/386 -v "$PWD/gnu:/gnu:ro" -v "$PWD/build:/out" i386/debian:13 sh /gnu/sys/hybride/construire.sh /out
cp xnu/sys/hybride/build/puredarwin/noyau.elf build/cd/boot/xnu
cp build/gnumach.gz build/cd/boot/
cp boot/grub.cfg build/cd/boot/grub/
docker build -q --platform linux/amd64 -t gnu-xnu-outils - < boot/Dockerfile >/dev/null
docker run --rm --platform linux/amd64 -v "$PWD/build:/b" gnu-xnu-outils grub-mkrescue -o /b/gnu-xnu.iso /b/cd >/dev/null 2>&1
ls -l build/gnu-xnu.iso
