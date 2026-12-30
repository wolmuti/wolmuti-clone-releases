#!/bin/bash
# Esegue uno script dentro la ISO, in QEMU. Uso: vm.sh NOME "comando" [opzioni di qemu...]
# Con ARCH=arm64 prova la ISO per ARM (più lento: serve LIMITE=1500).
# Il comando trova la cartella del progetto in /prove/uc e molto spazio in /prove.
QUI=$(cd "$(dirname "$0")" && pwd); ARCH=${ARCH:-amd64}
if [ $ARCH = arm64 ]; then L=${LAVORO:-/var/tmp/uc-arm}; Q="qemu-system-aarch64 -M virt -cpu max,pauth-impdef=on -bios /usr/share/qemu-efi-aarch64/QEMU_EFI.fd"; S=ttyAMA0; E=ttyS0; X="-chardev file,id=esito,path=@ -device pci-serial,chardev=esito"
else L=${LAVORO:-/var/tmp/uc-iso}; Q="qemu-system-x86_64 -cpu max"; S=ttyS0; E=ttyS1; X="-serial file:@"; fi
ISO=$(ls -t $L/*.iso | head -1); N=$1; C=$2; shift 2
D=$L/vm-$N; rm -rf "$D"; mkdir -p "$D/f"; cp -r "$QUI/.." "$D/f/uc"
printf '#!/bin/bash\nexec > /dev/'$E' 2>&1\nexport TMPDIR=/prove\ncd /prove\n%s\necho "uscita $?"\nsync\n' "$C" > "$D/f/via.sh"
truncate -s 14G "$D/prove.img"; mkfs.ext4 -q -L PROVE -d "$D/f" "$D/prove.img"
timeout ${LIMITE:-280} $Q -m ${RAM:-2500} -smp 2 -nographic -no-reboot -monitor none -serial file:$D/console.txt ${X/@/$D/esito.txt} \
  -kernel $L/iso/casper/vmlinuz -initrd $L/iso/casper/initrd \
  -append "boot=casper noprompt noswap console=$S systemd.mask=uclone.service systemd.mask=systemd-udev-settle.service systemd.unit=kernel-command-line.target systemd.run=\"/bin/bash -c 'mkdir /prove; mount LABEL=PROVE /prove; bash /prove/via.sh'\" systemd.run_success_action=poweroff systemd.run_failure_action=poweroff" \
  -drive file=$ISO,format=raw,if=none,id=cd,readonly=on -device virtio-scsi-pci -device scsi-cd,drive=cd -drive file=$D/prove.img,format=raw,if=virtio "$@" > /dev/null
echo "== $N"; tr -d '\r' < $D/esito.txt
