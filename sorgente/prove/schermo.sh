#!/bin/bash
# Avvia la ISO come farebbe un PC, sceglie una voce del menu e fotografa lo schermo. Uso: schermo.sh NOME bios|uefi "tasti del menu" [attesa...]
# Con ARCH=arm64 (solo uefi) prova la ISO per ARM.
if [ "${ARCH:-amd64}" = arm64 ]; then L=${LAVORO:-/var/tmp/uc-arm}; Q="qemu-system-aarch64 -M virt -cpu max,pauth-impdef=on -device virtio-gpu-pci -device usb-kbd -device usb-tablet"; else L=${LAVORO:-/var/tmp/uc-iso}; Q="qemu-system-x86_64 -cpu max -vga std"; fi
 ISO=$(ls -t $L/*.iso | head -1); O=$L/schermo-$1; rm -rf $O; mkdir -p $O; F=""
[ "${ARCH:-amd64}" = arm64 ] && F="-bios /usr/share/qemu-efi-aarch64/QEMU_EFI.fd"
[ $2 = uefi ] && [ -z "$F" ] && { cp /usr/share/OVMF/OVMF_VARS_4M.fd $O/vars.fd; F="-drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd -drive if=pflash,format=raw,file=$O/vars.fd"; }
truncate -s 2G $O/a.img; truncate -s 3G $O/b.img; printf 'label: gpt\nsize=1G\n' | sfdisk -q $O/a.img
mkfifo $O/m.in $O/m.out; timeout ${LIMITE:-400} ${Q%% -device*} -device qemu-xhci $(echo "$Q" | grep -o -- "-device.*") -m 2000 -smp ${CPU:-2} -display none $F -monitor pipe:$O/m -drive file=$ISO,format=raw,if=none,id=u,readonly=on -device usb-storage,drive=u,bootindex=1 \
  -drive file=$O/a.img,format=raw,if=none,id=a -device virtio-scsi-pci -device scsi-hd,drive=a -drive file=$O/b.img,format=raw,if=none,id=b -device nvme,serial=NUOVO,drive=b & Q=$!
exec 3>$O/m.in; cat $O/m.out > $O/monitor.txt & 
foto() { echo "screendump $O/$1.ppm" >&3; sleep 2; convert $O/$1.ppm $O/$1.png && rm $O/$1.ppm; }
# Il menu aspetta 10 s: si cerca quando appare guardando se lo schermo cambia, poi si manda la scelta.
sleep ${MENU:-9}; echo "sendkey up" >&3; sleep 1; foto menu; echo "sendkey home" >&3; for t in $3; do echo "sendkey $t" >&3; sleep 0.6; done
n=0; for s in ${@:4}; do sleep $s; n=$((n+1)); foto schermo$n; [ -s $O/tasti$n ] && true; done
echo quit >&3; wait $Q 2>/dev/null; rm -f $O/*.img; ls $O
