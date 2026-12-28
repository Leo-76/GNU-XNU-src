# GNU-XNU-src

Sources officielles XNU/Darwin (`xnu/`) et GNU (`gnu/`), non modifiées, rangées à la façon de FreeBSD.


## Arborescence

    xnu/ gnu/         bin sbin usr.bin usr.sbin lib sys contrib (un dossier par commande)
    release/          le DVD
    tools/            importer.py, qui retélécharge et range les sources
    boot/             ISO CD/DVD qui démarre les deux : `./boot/construire.sh`
    */sys/hybride/    ajouts du projet (le reste de sys/ n'est pas modifié)

GNU : le vrai GNU Mach, sans shell. XNU : un noyau d'apprentissage, pas celui d'Apple.
