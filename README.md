# vukery-os

A bare Linux system for pinball machines that run
[vukery](https://github.com/vukery/vukery). It's Debian with only what a game
needs, and X goes straight into the game's display. There's no desktop, no
display manager and no window manager.

Flash it, add a game, turn it on.

**Status: just started. Nothing here works yet.** Its docs will be on
[vukery.com](https://vukery.com), with the rest of vukery's.

## Why

A cabinet doesn't need a desktop. Without one:

- nothing can blank the screen, lock it, ask for a password, pop up a
  notification or offer an update in the middle of a game;
- boot is faster, and less runs in the background to cause stalls;
- every machine is built the same way, from the same image, with nothing set
  up by hand.

## Shape

- **Base:** minimal Debian (stable), with only Xorg, the GPU drivers, FFmpeg,
  the audio stack, uv, git, SSH and the network added.
- **Boot:** a systemd service runs `xinit`, with `vuk us` as the only X client,
  on a VT, as the machine's user. When the game exits, X exits and systemd
  restarts both. There's no auto-login.
- **X:** no screen blanking or DPMS, no cursor, and each display placed with
  `xrandr` before the game starts. vukery runs one media controller window
  per display.
- **Splash:** from power-on, the screen shows vukery's logo (`vuk` and a
  blinking cursor) over "brace for vukery…", the same screen the game shows
  while it loads, so nothing changes when the game takes over. No boot text.
- **Off:** whatever a cabinet never uses (Bluetooth, printing, ModemManager,
  avahi, and updates while a game runs).

## Steps

Each step is useful without the next:

1. **An install script** that turns a fresh minimal Debian into a vukery
   machine.
2. **An image** built from that script, so a machine is never set up by hand
   (x86 cabinet PCs first, probably with `mkosi`, built in CI).
3. **Other computers** later, such as a Raspberry Pi.

Still to settle: how a game gets onto the machine, Wi-Fi and SSH keys at the
first boot (there's never a default password), updates, and which GPU drivers
to include.

## Logo

`assets/favicon.svg` (and a 512 px `favicon.png`) is the `v_` from vukery's
logo. vukery's loading screen draws the full logo with JetBrains Mono Bold.

## Platforms

Linux only, on x86-64 cabinet PCs first.

## License

MIT, like vukery.
