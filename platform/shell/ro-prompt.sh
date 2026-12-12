# Ro-ASD: komut istemi camgöbeği (TRM-08 G).
# Fedora'nın bash-color-prompt.sh dosyası istemi yeşil (32) kurar; bu dosya ondan sonra okunur ve yalnız
# o varsayılanı Ro şemasının camgöbeğine (36) çevirir. Root (35), NO_COLOR ya da kullanıcının kendi
# PROMPT_COLOR / PS1 ayarı olduğunda hiçbir şey değişmez.
if [ -n "${BASH_VERSION:-}" ] && [ "${PROMPT_COLOR:-}" = "32" ] && [ "$(type -t prompt_setup_color_ps1)" = "function" ]; then
    PROMPT_COLOR=36
    prompt_setup_color_ps1
fi
