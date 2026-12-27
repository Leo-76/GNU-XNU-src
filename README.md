# GNU-XNU-src

Deux systèmes dont les sources officielles sont rangées comme dans
[freebsd-src](https://github.com/freebsd/freebsd-src) : `bin/`, `sbin/`, `usr.bin/`, `usr.sbin/`,
`lib/`, `libexec/`, `sys/`, `stand/`, `contrib/`.

| Arbre | Noyau (`sys/`) | Le reste |
|---|---|---|
| `xnu/` | XNU (Apple) | bibliothèques et commandes Darwin publiées par Apple |
| `gnu/` | GNU Mach et Hurd | glibc, commandes GNU, GCC, binutils, GDB, GRUB |

- Une commande, un dossier (`xnu/bin/ls`, `gnu/bin/ls`, ...). Le placement reprend celui de FreeBSD.
- Les gros paquets et les fichiers communs restent dans `contrib/`. Les pilotes XNU séparés sont dans `xnu/sys-kexts/`.
- Les fichiers ne sont pas modifiés, seulement déplacés.

**Ce dépôt ne se construit pas et ne démarre pas tel quel** : les systèmes de construction d'origine
attendent leur arborescence d'origine. Darwin n'est pas publié en entier par Apple (il manque des
parties de macOS).

## Licences

Code de tiers : chaque paquet garde ses fichiers de licence (APSL, GPL, LGPL, BSD, ...). À conserver.

## Origine

[PROVENANCE.md](PROVENANCE.md) donne l'archive et la somme SHA-256 de chaque dossier.
`python3 tools/importer.py DOSSIER DOSSIER_TELECHARGEMENTS` refait l'arbre (volume sensible à la casse).
