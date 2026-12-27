#!/usr/bin/env bash
set -euo pipefail

volume_serial=${1/-/}
device="/dev/disk/by-id/nvme-Amazon_Elastic_Block_Store_$volume_serial"
data_directory=/var/lib/software-support-tracker

for _ in {1..90}; do
    test -b "$device" && break
    sleep 2
done
test -b "$device"

if mountpoint -q "$data_directory"; then
    mounted_device=$(findmnt -nr -o SOURCE --mountpoint "$data_directory")
    test "$(readlink -f "$mounted_device")" = "$(readlink -f "$device")"
else
    signatures=$(wipefs --noheadings --output TYPE "$device")
    if [ -z "$signatures" ]; then
        mkfs.ext4 "$device"
    elif [ "$signatures" != ext4 ]; then
        echo "Refusing to mount a data volume with unexpected signatures." >&2
        exit 1
    fi

    install -d -m 0750 "$data_directory"
    mount -t ext4 -o nodev,nosuid "$device" "$data_directory"
fi

install -d -o 10001 -g 10001 -m 0750 "$data_directory/sqlite"
