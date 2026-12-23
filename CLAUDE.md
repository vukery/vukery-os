# vukery-os: notes for agents

vukery-os is a USB installer image for pinball machines that run vukery
(`../vukery`): a bare Debian with no desktop, where X goes straight into `vuk us`.
It's built with mkosi: `mkosi.images/system` is the OS written to the disk, and
the top-level config is the installer that carries it. `--architecture=arm64`
builds the Raspberry Pi's image instead (Pi 3, 4 and 5): the system's disk itself,
flashed to a card, set up from `vukery-os.txt` on its boot partition. What's only
one architecture's is in `mkosi.conf.d/` drop-ins (`[Match] Architecture=`) and the
system's `pi/`; the rest is shared. README.md says how it's used and built.

**It only builds on Linux.** This Mac can't build it, so CI does
(`.github/workflows/image.yml`: x86 on ubuntu-24.04, the Pi on ubuntu-24.04-arm,
each booted in QEMU). Say plainly what was built and booted, and what
was only written.

**User docs live in vukery's `docs/`** (`../vukery`, published to vukery.com), not
here: how to install, flash and set up vukery-os is a page there, built with vukery's
mkdocs and listed in its `nav` and `docs/status.md`. This repo's README stays short and
points there.

**Build notes live in `notes/`, which is git-ignored:** `notes/DECISIONS.md`
holds every decision, newest first, with what was decided, why, and what it
costs. Never link to `notes/` from a committed file.

When a decision conflicts with your instincts, the decision wins. If you
think one is wrong, say so instead of working around it.

## Hard rules

- **Nothing but praise for MPF and the Mission Pinball team** (and for the
  distros and tools this is built on). Describe what vukery-os does, never
  what something else gets wrong.
- **Linux only:** x86-64 cabinet PCs, and the Raspberry Pi 3 and later, as an
  image of its own (no installer). A change to the shared system reaches both.
- **X with no window manager**, never a desktop, display manager or
  compositor (decision 001).
- **Never a default password.** Access is set up at the first boot.
- **Super light (user):** only what the production machine needs, plus SSH.
  A package goes in only when a game needs it, never with what it recommends
  (`WithRecommends=no`).
- **One image for every machine:** nothing machine-specific in it (no SSH host
  keys or machine-id). Each machine's own setup happens in the installer or at
  its first boot.
- **No install scripts for users** (user's call): you download the image, flash
  it and boot.
- vukery's rules still hold for anything that touches it: environments
  (`VUK_ENV`), coil safety, and every command reading "vuk ___". The `vuk on`
  side of the bare setup belongs in vukery (`vukery/service.py`), not here.

## Conventions

- Shell scripts are `bash` with `set -euo pipefail`, pass `shellcheck`, and
  can be run twice safely.
- Lines of 100 at most. Comment the lines that need a reason, not every line.
- Larger work goes on a branch and is merged `--no-ff` into `main`.
- Commit or push only when the user asks.
