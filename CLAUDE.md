# vukery-os: notes for agents

vukery-os is a bare Debian system for pinball machines that run vukery
(`../vukery`): no desktop, and X goes straight into `vuk us`. README.md says
what it is and the steps.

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
- **Linux only, x86-64 cabinet PCs first.** A Raspberry Pi comes later, as
  its own image.
- **X with no window manager**, never a desktop, display manager or
  compositor (decision 001).
- **Never a default password.** Access is set up at the first boot.
- **Lean:** a package or service goes in only when a game needs it.
- vukery's rules still hold for anything that touches it: environments
  (`VUK_ENV`), coil safety, and every command reading "vuk ___". The `vuk on`
  side of the bare setup belongs in vukery (`vukery/service.py`), not here.

## Conventions

- Shell scripts are `bash` with `set -euo pipefail`, pass `shellcheck`, and
  can be run twice safely.
- Lines of 100 at most. Comment the lines that need a reason, not every line.
- Larger work goes on a branch and is merged `--no-ff` into `main`.
- Commit or push only when the user asks.
