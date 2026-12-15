# vukery-os

A USB installer for pinball machines that run
[vukery](https://github.com/vukery/vukery): download the image, flash it to a
stick, boot the cabinet PC from it, and a few minutes later the machine boots
straight into its game.

vukery-os is Debian with only what a game needs. There's no desktop, no
display manager and no window manager: X goes straight into the game.

**Status: just started. The image hasn't been booted on a machine yet.** Its
docs will be on [vukery.com](https://vukery.com), with the rest of vukery's.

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
   - the disk to install to (8 GB or more), and asks you to type `erase`
     before wiping it;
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
   - **copying over the network,** if anything above needs it: the stick joins
     the network and shows a one-time password and what to run from a computer
     on the same network:

     ```sh
     scp -r ./grand-prix install@vukery-installer.local:game     # the game
     scp ~/.ssh/id_ed25519.pub install@vukery-installer.local:keys # your key
     scp install@vukery-installer.local:deploy-key.pub .        # the machine's
     ```

     The last one is the machine's deploy key, to add on the git host (the
     screen shows it too). If the name isn't found, the screen shows the
     stick's address. Press Enter when done: the login is closed;
   - a name for the machine, suggested from the game (`grand-prix`): it's
     `<name>.local` on the network, so each machine needs its own;
   - the time zone;
   - which way up the screen is mounted (Grand Prix's is upside down);
   - the sound card the game plays on.
6. Take the stick out and restart. The first boot, with the network plugged
   in, downloads your keys and the game. From then on, the game starts at
   every boot.

## Changing it later: Repair

Boot the stick again and choose **Repair**. It erases nothing. You can change
the machine's:

- network, including **no network**: once the game is set up, nothing can
  reach the machine, SSH included, until Repair turns the network back on;
- time zone;
- screen rotation;
- sound card;
- name;
- your password;
- SSH keys, copied over the network or downloaded at the next boot;
- game, from a drive (put it in the stick's `game` folder), by git, or copied
  over the network: the one there now is kept as `game.previous`.

Changes that need the network happen at the next boot. Over SSH, `iwctl`
(Wi-Fi) and `networkctl` work as on any Debian.

## What's on it

Packages come without anything they only recommend:

- **X, with no desktop or window manager:** Xorg (with its built-in
  `modesetting` driver), `xinit`, `xrandr`, Mesa for OpenGL, and firmware for
  AMD and Intel GPUs and Realtek network cards;
- **sound:** ALSA, played through OpenAL, with no sound server;
- **video and sound decoding:** the `ffmpeg` command;
- **the game:** `git`, and `uv` with Python 3.15 already installed;
- **finding it:** the machine answers as `<name>.local` (`ssh you@grand-prix.local`),
  by systemd-resolved's multicast DNS, with no extra daemon;
- **access:** SSH as `vukery` (password `pinball` unless you changed it; keys only, once yours
  are in), with `sudo`;
- **the network:** wired, by DHCP (systemd-networkd).

The game runs as the `vukery` user, which has no password and no sudo:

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
mkosi --force build     # mkosi.output/vukery-os-installer.raw
```

It builds two images:

- `mkosi.images/system`: the system the installer writes to the disk;
- the installer itself (`mkosi.conf` at the top), which carries the system
  image.

CI (`.github/workflows/image.yml`) builds both on every push. A `vX.Y.Z` tag
publishes the image as a release.

## License

MIT, like vukery.
