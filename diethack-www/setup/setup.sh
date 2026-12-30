#!/bin/bash

set -e

sed -i 's/^CheckSpace/#CheckSpace/' /etc/pacman.conf

# Verify the archived package signatures at the original build date.
export LD_PRELOAD=/mirror/clock.so
export FAKETIME='@2015-12-07 22:48:00'
export FAKETIME_DONT_FAKE_MONOTONIC=1
export FAKETIME_ONLY_CMDS=gpg,gpg2,gpg-agent

snapshot() {
    local core=/mirror/$1/core/os/x86_64
    if compgen -G "$core/archlinux-keyring-*.pkg.tar.xz" >/dev/null; then
        bsdtar -xf "$core"/archlinux-keyring-*.pkg.tar.xz \
            -C / usr/share/pacman/keyrings
        pacman-key --populate archlinux
    fi
    echo "Server = file:///mirror/$1/\$repo/os/\$arch" \
        > /etc/pacman.d/mirrorlist
}

# Pacman changed its database format on 2014-12-29.
snapshot 2014/12/28
pacman -Syyuu --noconfirm

snapshot 2014/12/29
pacman -Syy --noconfirm pacman
pacman-db-upgrade
pacman -Syyuu --noconfirm

snapshot 2015/09/01
pacman -Syyuu --noconfirm
pacman -S --noconfirm --needed base base-devel rsyslog sudo
paccache -rk0

# user
useradd -u 1000 -m user -G wheel
chmod +w /etc/sudoers
echo '%wheel ALL=(ALL) NOPASSWD: ALL' >> /etc/sudoers
chown -R user:user /diethack-www

pacman -S --noconfirm --needed git imagemagick npm openssh

unset LD_PRELOAD FAKETIME FAKETIME_DONT_FAKE_MONOTONIC FAKETIME_ONLY_CMDS
ln -s /diethack-www/node_modules/grunt-cli/bin/grunt /usr/bin/grunt
sudo -u user bash -l /diethack-www/setup/as-user.sh

paccache -rk0

archive=https://archive.archlinux.org/repos/2015/09/01
echo "Server = $archive/\$repo/os/\$arch" > /etc/pacman.d/mirrorlist
