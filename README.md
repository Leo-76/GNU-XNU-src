# GNU-XNU-src


| Arbre | Noyau (`sys/`) | Le reste |
|---|---|---|
| `xnu/` | XNU (Apple) | bibliothèques et commandes Darwin publiées par Apple |
| `gnu/` | GNU Mach et Hurd | glibc, commandes GNU, GCC, binutils, GDB, GRUB |

- Une commande, un dossier (`xnu/bin/ls`, `gnu/bin/ls`, ...). Le placement reprend celui de FreeBSD.
- Les gros paquets et les fichiers communs restent dans `contrib/`. Les pilotes XNU séparés sont dans `xnu/sys-kexts/`.



