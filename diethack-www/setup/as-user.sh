#!/bin/bash

set -e

cd /diethack-www/diethack.git/pkg/archlinux
git config --global url.file:///diethack-www/diethack.git.insteadOf \
    https://github.com/diethack/diethack
makepkg -sc --noconfirm
sudo pacman -U --noconfirm python2-diethack-1.0.0-1-any.pkg.tar.xz
rm python2-diethack-1.0.0-1-any.pkg.tar.xz
