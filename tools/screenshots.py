#!/usr/bin/env python3
"""The installer's screens, as pictures for vukery's docs.

Boots the USB image in QEMU next to an empty disk, answers the installer's questions the way
someone at the machine would (a wired network, the game copied over the network, a sound card),
and saves the screen at each step as a PNG.

    sudo tools/screenshots.py mkosi.output/vukery-os-installer_X.raw screenshots/

Linux with QEMU and OVMF (CI installs them). Takes a few minutes with KVM.
"""

import hashlib
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import zlib
from pathlib import Path

OVMF_CODE = Path("/usr/share/OVMF/OVMF_CODE_4M.fd")
OVMF_VARS = Path("/usr/share/OVMF/OVMF_VARS_4M.fd")

# no blinking cursor, so a screen that's done drawing stays the same
EXTRA = "vt.global_cursor_default=0"

KEYS = {
    " ": "spc",
    "-": "minus",
    ".": "dot",
    "/": "slash",
    ":": "shift-semicolon",
    "@": "shift-2",
    "_": "shift-minus",
}


class Machine:
    """QEMU, through its monitor."""

    def __init__(self, stick: Path, scratch: Path) -> None:
        disk = scratch / "disk.raw"
        vars_file = scratch / "vars.fd"
        self.socket_path = scratch / "monitor.sock"
        self.scratch = scratch

        with disk.open("wb") as file:
            file.truncate(20 * 1024**3)            # an empty 20 GB disk, sparse
        shutil.copy(OVMF_VARS, vars_file)

        kvm = ["-enable-kvm", "-cpu", "host"] if Path("/dev/kvm").exists() else []
        command = [
            "qemu-system-x86_64",
            *kvm,
            "-machine", "q35",
            "-m", "2048",
            "-smp", "2",
            "-display", "none",
            "-vga", "std",
            "-no-reboot",
            "-drive", f"if=pflash,format=raw,readonly=on,file={OVMF_CODE}",
            "-drive", f"if=pflash,format=raw,file={vars_file}",
            # the stick, on USB as it is at the machine (and left as it was)
            "-device", "qemu-xhci",
            "-drive", f"if=none,id=stick,format=raw,snapshot=on,file={stick}",
            "-device", "usb-storage,drive=stick",
            "-drive", f"file={disk},format=raw,if=virtio",
            "-nic", "user,model=virtio-net-pci",
            # a sound card, for the sound question
            "-audiodev", "none,id=sound",
            "-device", "intel-hda",
            "-device", "hda-output,audiodev=sound",
            "-smbios", f"type=11,value=io.systemd.stub.kernel-cmdline-extra={EXTRA}",
            "-monitor", f"unix:{self.socket_path},server,nowait",
        ]
        self.process = subprocess.Popen(command)

        for _ in range(100):
            if self.socket_path.exists():
                break
            time.sleep(0.1)
        self.monitor = socket.socket(socket.AF_UNIX)
        self.monitor.connect(str(self.socket_path))
        self._read()

    def _read(self) -> str:
        self.monitor.settimeout(1)
        said = b""
        try:
            while not said.endswith(b"(qemu) "):
                said += self.monitor.recv(4096)
        except TimeoutError:
            pass
        return said.decode(errors="replace")

    def command(self, line: str) -> str:
        self.monitor.sendall(f"{line}\n".encode())
        return self._read()

    def type(self, text: str, enter: bool = True) -> None:
        for character in text:
            key = KEYS.get(character, character)
            if character.isupper():
                key = f"shift-{character.lower()}"
            self.command(f"sendkey {key}")
        if enter:
            self.command("sendkey ret")

    def screen(self) -> bytes:
        """The screen, as a PNG."""
        dump = self.scratch / "screen.ppm"
        dump.unlink(missing_ok=True)
        self.command(f"screendump {dump}")
        for _ in range(50):
            if dump.exists() and dump.stat().st_size > 0:
                break
            time.sleep(0.1)
        time.sleep(0.2)
        return png(dump.read_bytes())

    def settled(self, before: bytes = b"", seconds: float = 3, longest: float = 600) -> bytes:
        """The screen once it has changed from ``before`` and stayed the same for ``seconds``."""
        started = time.monotonic()
        last = self.screen()
        same_since = time.monotonic()
        while time.monotonic() - started < longest:
            time.sleep(1)
            now = self.screen()
            if now != last:
                last, same_since = now, time.monotonic()
            elif now != before and time.monotonic() - same_since >= seconds:
                return now
        print(f"  (still changing after {longest} seconds)", file=sys.stderr)
        return last

    def stop(self) -> None:
        self.process.kill()
        self.process.wait()


def png(ppm: bytes) -> bytes:
    """A binary PPM (P6, what QEMU's screendump writes) as a PNG."""
    # "P6 WIDTH HEIGHT 255", each followed by one whitespace byte, then the pixels
    fields: list[bytes] = []
    at = 0
    while len(fields) < 4:
        end = at
        while ppm[end] not in b" \t\n\r":
            end += 1
        if end > at:
            fields.append(ppm[at:end])
        at = end + 1
    width, height = int(fields[1]), int(fields[2])
    pixels = ppm[at : at + width * height * 3]
    stride = width * 3
    rows = b"".join(b"\0" + pixels[y * stride : (y + 1) * stride] for y in range(height))

    def chunk(kind: bytes, data: bytes) -> bytes:
        body = kind + data
        return len(data).to_bytes(4, "big") + body + zlib.crc32(body).to_bytes(4, "big")

    header = width.to_bytes(4, "big") + height.to_bytes(4, "big") + bytes([8, 2, 0, 0, 0])
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(rows, 9))
        + chunk(b"IEND", b"")
    )


def main() -> int:
    stick, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    scratch = Path(tempfile.mkdtemp())
    machine = Machine(stick, scratch)
    shown: list[str] = []

    def shot(name: str, before: bytes = b"", seconds: float = 3, longest: float = 600) -> bytes:
        picture = machine.settled(before, seconds, longest)
        (out / f"{name}.png").write_bytes(picture)
        shown.append(name)
        print(f"{name}: {hashlib.sha256(picture).hexdigest()[:8]}", flush=True)
        return picture

    def answer(text: str, name: str, seconds: float = 3, longest: float = 120) -> bytes:
        before = machine.screen()
        machine.type(text)
        return shot(name, before, seconds, longest)

    try:
        # the boot, then the first question: give it time
        shot("01-start", seconds=8, longest=300)
        answer("1", "02-disk")
        answer("1", "03-erase")
        # writing the disk: its progress line changes every second until it's done
        answer("erase", "04-password", seconds=8, longest=900)
        answer("", "05-network")
        answer("1", "06-wired")
        answer("", "07-game")
        answer("2", "08-ssh-keys")                 # copy it over the network
        answer("1", "09-pairing", seconds=10)      # the keys too: the pairing code
        answer("", "10-name", seconds=5)           # no computer here: go on without it
        answer("grandprix", "11-time-zone")
        answer("1", "12-rotation")
        answer("1", "13-sound")
        # the tone plays for up to 15 seconds, then it asks
        answer("1", "14-test-tone", seconds=16, longest=90)
        answer("1", "15-installed")
    finally:
        machine.stop()
        shutil.rmtree(scratch, ignore_errors=True)

    print(f"{len(shown)} screens in {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
