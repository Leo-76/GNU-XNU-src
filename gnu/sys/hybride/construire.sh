#!/bin/sh
# Compile le vrai GNU Mach (../gnumach) avec MIG (../../usr.bin/mig), sans les modifier.
# A lancer dans un conteneur Debian i386 ; voir boot/construire.sh. Sortie : $1/gnumach.gz
set -eu
GNU=$(cd "$(dirname "$0")/../.." && pwd); OUT=$1
apt-get update -qq >/dev/null
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq gcc libc6-dev make bison flex gawk binutils patch xz-utils texinfo >/dev/null 2>&1
rm -rf /tmp/w && mkdir /tmp/w && cp -a "$GNU/sys/gnumach" "$GNU/usr.bin/mig" /tmp/w && cd /tmp/w
# git ne garde pas les dates : sans cela autotools veut tout regenerer
find . -exec touch -d 2020-01-01 {} +
find . -name aclocal.m4 -exec touch -d 2020-01-02 {} +
find . \( -name configure -o -name Makefile.in -o -name '*.h.in' \) -exec touch -d 2020-01-03 {} +
find . -name '*.info*' -exec touch -d 2020-01-04 {} +
T=i686-gnu
for t in gcc ld nm ar ranlib objcopy strip cpp; do ln -sf /usr/bin/$t /usr/local/bin/$T-$t; done
# deux symboles de la libc de Debian 13 a autoriser (sur la copie)
sed -i 's/^clib_routines := /clib_routines := __udivmoddi4 __rel_iplt_start __rel_iplt_end /' gnumach/Makefile.in
touch -d 2020-01-03 gnumach/Makefile.in
# en-tetes, puis MIG, puis le noyau
mkdir gnumach/b && cd gnumach/b
../configure --host=$T --prefix=/usr >/dev/null
make -s install-data DESTDIR=/tmp/h >/dev/null 2>&1
cd /tmp/w/mig
./configure --target=$T TARGET_CPPFLAGS="-isystem /tmp/h/usr/include" >/dev/null
make -s >/dev/null 2>&1 && make -s install >/dev/null 2>&1
cd /tmp/w/gnumach/b && rm -rf ./*
# pilotes Linux d'epoque desactives : ils ne compilent pas avec GCC 14
../configure --host=$T --prefix=/usr --enable-device-drivers=none LDFLAGS=-no-pie \
  CFLAGS='-g -O1 -fno-strict-aliasing -fcf-protection=none -march=i686 -mno-sse -mno-mmx -fno-omit-frame-pointer -fcommon -fno-pie -fno-pic -fno-stack-protector' >/dev/null
make -s -j4 gnumach.gz >"$OUT/gnumach.log" 2>&1 || { tail -30 "$OUT/gnumach.log"; exit 1; }
cp gnumach.gz "$OUT/"
