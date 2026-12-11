#!/usr/bin/env bash
# Gera o QuantumCalc.flatpak e instala para o usuário atual.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"

APP_ID=io.github.quantumcalc.Calculadora
FLATHUB=https://dl.flathub.org/repo/flathub.flatpakrepo

if ! command -v flatpak >/dev/null; then
    echo "Instale o Flatpak primeiro (Ubuntu/Debian: sudo apt install flatpak)." >&2
    exit 1
fi

flatpak remote-add --user --if-not-exists flathub "$FLATHUB"
flatpak install --user --noninteractive --or-update flathub org.flatpak.Builder

flatpak run org.flatpak.Builder --user --force-clean --disable-rofiles-fuse \
    --install-deps-from=flathub --repo=_repo _build "$APP_ID.yml"

flatpak build-bundle --runtime-repo="$FLATHUB" _repo QuantumCalc.flatpak "$APP_ID"
flatpak install --user --noninteractive --reinstall ./QuantumCalc.flatpak

echo
echo "Pronto: $PWD/QuantumCalc.flatpak"
echo "Abrir:  flatpak run $APP_ID"
