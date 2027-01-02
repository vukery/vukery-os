# vukery-os

A USB installer for pinball machines that run
[vukery](https://github.com/vukery/vukery): download the image, flash it to a
stick, boot the cabinet PC from it, and a few minutes later the machine boots
straight into its game.

vukery-os is Debian with only what a game needs. There's no desktop, no
display manager and no window manager: X goes straight into the game.

**Status: early.** The [releases](https://github.com/vukery/vukery-os/releases)
install and run Grand Prix (an Intel PC with a USB sound card) and COMBAT;
other machines haven't tried it yet. Its user docs are with vukery's, in
[Running a machine: vukery-os](https://github.com/vukery/vukery/blob/main/docs/running/vukery-os.md).

## Installing a machine

![The installer](assets/installer.png)

1. Download `vukery-os-<version>.img.xz` from the
   [releases](https://github.com/vukery/vukery-os/releases).
2. Flash it to a USB stick (4 GB or more) with balenaEtcher, Raspberry Pi
   Imager, or `xz -dc vukery-os-*.img.xz | sudo dd of=/dev/sdX bs=4M`.
3. **Optional: put your game on the stick.** Unplug and replug it: it shows
   up as a drive named `VUKERY`. Copy your game's files into its `game`
   folder (`config/`, `modes/`, `pyproject.toml`, and `.git` to update it
   with git later), then eject it. A game on another USB drive works too.
4. In the PC's firmware settings: boot in UEFI mode, with Secure Boot off.
5. Boot from the stick. It asks for:
   - Install or Repair (below);
   - the disk to install to (16 GB or more), and asks you to type `erase`
     before wiping it. If it already has vukery-os with a game, it offers to
     keep the game's data (audits, settings, high scores): it goes back into
     the game at the first boot, once the game is in place. The machine's SSH
     host keys are kept too, so computers that know it don't warn that it
     changed;
   - a new password for `vukery` (Enter keeps `pinball`);
   - the network: wired or Wi-Fi, automatic or a fixed address;
   - the game: the one it found on a drive, one to download with git, or one
     to copy over the network. For git, SSH is best (`git@github.com:you/game.git`;
     a GitHub, GitLab or Bitbucket https URL is turned into one): the machine gets
     its own key, to add to the repository as a read-only deploy key. Then a
     private game downloads, and later pulls, with no user name or password. A
     public game still comes over https if the key isn't added;
   - SSH keys, to log in without the password: copied over the network, or
     downloaded at the first boot (`https://github.com/you.keys`);
   - **pairing,** if anything above needs the network: the stick joins it and
     shows a code. On a computer on the same network, in the game's folder
     (vukery 0.0.96 or later):

     ```sh
     vuk in 4821-7730-a3f9
     ```

     It checks it's talking to that stick, sends the game and your SSH keys,
     and prints the machine's deploy key to add on the git host. The installer
     moves on by itself. With no vukery on that computer, press Enter to go on
     without it;
   - a name for the machine, suggested from the game (`grand-prix`): it's
     `<name>.local` on the network, so each machine needs its own;
   - the time zone;
   - which way up the screen is mounted (Grand Prix's is upside down);
   - the sound card the game plays on, with a test tone. Cards that only play
     to a screen (HDMI) come last, marked.
6. Take the stick out and restart, with the network plugged in. The first
   boot downloads what's left (a game from git, keys from a URL) and sets up
   the game's packages, which takes a few minutes. From then on, the game
   starts at every boot.

The installer's text is big: Terminus Bold, doubled on screens 1400 pixels
tall or more.

## Playing from the stick

The stick can run the game itself, with no disk erased. On a stick of 8 GB or
more, with a game in `VUKERY`, the installer's first choice is **Play (the game)
from this stick**. It asks the same questions as Install, makes a state
partition in the stick's free space, and adds a boot entry that starts the
system's slot the stick carries. Its boot menu shows for 3 seconds: the game,
or the installer (Repair lists the stick too).

It starts slower than a disk, keeps its logs in memory, and is updated by
flashing a newer release (`vukery-os update` says so). It's not offered on a PC
whose disk has vukery-os, and Install and Repair say to take a stick that plays
out: both have a partition named `vukery-state`, and the boot mounts either.

## Changing it later: Repair

Boot the stick again and choose **Repair**. It erases nothing. You can change
the machine's:

- network, including **no network**: once the game is set up, nothing can
  reach the machine, SSH included, until Repair turns the network back on;
- time zone;
- screen rotation;
- sound card;
- name;
- the `vukery` password;
- SSH keys, copied over the network or downloaded at the next boot;
- game, from a drive (put it in the stick's `game` folder), by git, or copied
  over the network: the one there now is kept as `game.previous`;
- system: **Update vukery-os** to the stick's version, with no network (see
  Updating).

Changes that need the network happen at the next boot. Over SSH, `iwctl`
(Wi-Fi) and `networkctl` work as on any Debian.

## Updating

The system is read-only, in one of two slots on the disk. An update goes into
the other one:

```sh
vukery-os                 # the version running, both slots, what boots next
sudo vukery-os update     # download the latest release into the other slot
```

The game's maintenance menu does the same with **UPDATE**, after the game itself, and
offers to reboot into it: the game's user may run `sudo vukery-os update` and
`sudo systemctl reboot` with no password, and nothing else.

The next power-on runs the new version; the old one stays in its slot. It's
safe to switch off at any point: the new version only becomes what boots once
all of it is written. If it can't get through a boot in three tries, the
machine goes back to the old one by itself.

From a stick instead (no network): flash the new release, boot it, and pick
Repair, then **Update vukery-os**.

There's no `apt install` on a machine: what's in the system comes with a
release.

## What's on the disk

- **The ESP:** the boot menu (systemd-boot, hidden: hold Space to see it), and
  each version's UKI (kernel, initrd and command line), which names its slot;
- **two system slots** of 4 GB, read-only (erofs), each labeled with its
  version (`vukery-os_0.0.4`), or `_empty`;
- **the state partition,** the rest of the disk: what the machine writes.
  It's layered over the system's `/etc`, `/var`, `/home` (the game is in
  `/home/vukery/game`) and `/root`, so the system itself never changes.

## What's on it

Packages come without anything they only recommend:

- **X, with no desktop or window manager:** Xorg (with its built-in
  `modesetting` driver), `xinit`, `xrandr`, Mesa for OpenGL, and firmware for
  AMD and Intel GPUs, Realtek network cards and common Wi-Fi cards (Intel,
  Realtek, Atheros, MediaTek);
- **sound:** ALSA, played through OpenAL, with no sound server. The installer
  sets the card by its name, so a USB card stays the one used;
- **video and sound decoding:** the `ffmpeg` command;
- **the game:** `git`, and `uv` with Python 3.15 already installed;
- **finding it:** the machine answers as `<name>.local` (`ssh vukery@grandprix.local`),
  by systemd-resolved's multicast DNS, with no extra daemon;
- **the game's output:** `journalctl -u vukery -f`, as `vukery` (no `sudo`);
- **access:** SSH as `vukery` (password `pinball` unless you changed it; keys only, once yours
  are in), with `sudo`, and `rsync` to copy a game over;
- **the network:** wired or Wi-Fi (iwd), by DHCP or a fixed address
  (systemd-networkd).

**Switching it off at the wall is fine.** Machines are, every day:

- the system can't be written to at all, and updates never touch the one
  running;
- the state partition is checked and repaired at every boot
  (`fsck.repair=yes`), with no one there to answer;
- vukery writes each data file whole and on the disk before it replaces the
  old one (vukery 0.0.93 and later), so audits, settings and high scores
  survive a power cut.

**The boot is quiet:** no status lines over the game's screen
(`systemd.show_status=no`), and no TPM services, which fail on a PC with no
TPM. `systemctl --failed` and `journalctl -b` still have it all.

**It boots to vukery's loading screen:** `vuk`, the blinking cursor and
"brace for vukery…", from early in the boot until the game draws the same
screen, turned the way the screen is mounted. It's a Plymouth theme for each
rotation (`/usr/share/plymouth/themes/vukery-*`); `tools/splash.py` draws its
pictures.

![The boot splash](assets/splash.png)

The game runs as the `vukery` user, the same one you log in as:

- **Starting:** `vukery.service` logs it in on the first console and starts
  X with `uv run vuk us` as its only program.
- **The screen:** no blanking, no power saving and no mouse cursor.
- **Restarts:** when the game stops, both start again.
- **Several displays:** copy `/usr/lib/vukery-os/screens.example` to
  `/etc/vukery-os/screens`. It's a script of `xrandr` lines that places each
  monitor before the game starts.

## Building the image

On Linux, with [mkosi](https://github.com/systemd/mkosi) (v27):

```sh
mkdir -p mkosi.output
version="$(tools/version)"      # from git; it also sets the slot the UKI boots
mkosi --image-version="$version" --force build
```

It builds two images:

- `mkosi.images/system`: the system. Its root partition and UKI are split
  out: they're what the installer writes, and what updates download. Its
  whole disk image is for trying it in a VM;
- the installer itself (`mkosi.conf` at the top), which carries the system's
  root partition and UKI.

CI (`.github/workflows/image.yml`) builds both on every push, then boots the
system in a VM and runs `/usr/lib/vukery-os/check` (read-only system, its own
slot, the writable layers, the ESP); it fails if anything does. A `vX.Y.Z`
tag publishes a release: the USB image, and `vukery-os_<version>.root.raw.xz`,
`vukery-os_<version>.efi` and `SHA256SUMS` for updates.

## License

MIT, like vukery.
