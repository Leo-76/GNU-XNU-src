# Choix fait au menu de demarrage : userland=xnu -> programmes Darwin seuls, sinon programmes GNU.
case " $(/bin/sysctl -n kern.bootargs 2>/dev/null) " in
*" userland=xnu "*)
    export PATH=/bin:/sbin SHELL=/bin/bash PS1='Hybride-XNU:\w# '
    exec /bin/bash --noprofile --norc ;;
*)  export PS1='Hybride-GNU:\w# ' ;;
esac
