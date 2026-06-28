#!/bin/bash

INSTALL_LOCATION=/home/libs

mkdir -p $INSTALL_LOCATION

echo "===============================Installing deps==============================="
sudo apt install git python3 python3-distutils python3-gi python3-gi-cairo python3-pyudev python3-xdg python3-evdev gettext meson appstream-util desktop-file-utils python3-matplotlib python3-scipy -y

echo "===============================Clone repo==============================="
cd $INSTALL_LOCATION
git clone https://github.com/berarma/oversteer.git
cd oversteer

echo "===============================Building==============================="
meson setup build

echo "===============================Installing==============================="
cd build
ninja install

echo "===============================Udev setup==============================="
echo 'SUBSYSTEM=="input", ATTRS{idVendor}=="046d", ATTRS{idProduct}=="c262", KERNEL=="event*", SYMLINK+="input/g920"' | sudo tee /etc/udev/rules.d/99-g920-symlink.rules

echo "===============================Reload udev==============================="
sudo udevadm control --reload-rules && sudo udevadm trigger