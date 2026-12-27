# GNU-XNU-src


| Arbre | Noyau (`sys/`) | Le reste |
|---|---|---|
| `xnu/` | XNU (Apple) | bibliothèques et commandes Darwin publiées par Apple |
| `gnu/` | GNU Mach et Hurd | glibc, commandes GNU, GCC, binutils, GDB, GRUB |

- Une commande, un dossier (`xnu/bin/ls`, `gnu/bin/ls`, ...). Le placement reprend celui de FreeBSD.
- Les gros paquets et les fichiers communs restent dans `contrib/`. Les pilotes XNU séparés sont dans `xnu/sys-kexts/`.


## Licences


## Origine

[PROVENANCE.md](PROVENANCE.md) donne l'archive et la somme SHA-256 de chaque dossier.
`python3 tools/importer.py DOSSIER DOSSIER_TELECHARGEMENTS` refait l'arbre (volume sensible à la casse).
