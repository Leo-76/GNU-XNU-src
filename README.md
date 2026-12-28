# GNU-XNU-src


| Arbre | Noyau (`sys/`) | Le reste |
|---|---|---|
| `xnu/` | XNU (Apple) | bibliothèques et commandes Darwin publiées par Apple |
| `gnu/` | GNU Mach et Hurd | glibc, commandes GNU, GCC, binutils, GDB, GRUB |

## Arborescence

Les deux arbres suivent la même organisation :

    bin/ sbin/        commandes de base et d'administration, un dossier par commande
    usr.bin/ usr.sbin/  autres commandes
    libexec/          programmes lancés par d'autres programmes (xnu/)
    lib/              bibliothèques
    sys/              noyau
    sys-kexts/        pilotes XNU séparés (xnu/)
    stand/            démarrage (gnu/)
    share/ tools/ tests/  réglages de construction, scripts et essais de Darwin (xnu/)
    contrib/          gros paquets et fichiers communs

À la racine : `release/` (le DVD), `tools/importer.py` (retélécharge et range les sources).

- Une commande, un dossier (`xnu/bin/ls`, `gnu/bin/ls`, ...). Le placement reprend celui de FreeBSD.
- Les gros paquets et les fichiers communs restent dans `contrib/`. Les pilotes XNU séparés sont dans `xnu/sys-kexts/`.



