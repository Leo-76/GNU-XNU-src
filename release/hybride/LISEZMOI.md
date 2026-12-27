# DVD à deux consoles : GNU et XNU

Menu UEFI : 1. console GNU (programmes de Debian 13) ; 2. console XNU (programmes Darwin de
PureDarwin) ; 3. sans échec ; 4. série. Les deux tournent sur le même noyau hybride XNU/Linux
([XNU-hybride-lx-sources](https://github.com/Leo-76/XNU-hybride-lx-sources)). Compte `root` / `root`.

**Les programmes du DVD ne sont pas compilés depuis les dossiers `xnu/` et `gnu/` de ce dépôt** :
ils viennent de l'image publiée `hybride-lx-console-2026-12-24`, modifiée par `construire.sh`.

Essayé sous QEMU seulement (q35, 6 Go, 1 processeur). Pas sur un vrai PC, ni Parallels, ni VirtualBox.
Pas de démarrage BIOS.
