# Power-Cycle Recovery

A BC-250 can hang so hard that it drops off the network: no ping and no remote login. Cutting mains power and restoring it brings the board back. With a smart plug you can do this remotely.

The board only starts by itself when `AUTO_PWRON1` is on pins 1-2, the default (see [Pinouts](../hardware/pinouts.md#auto_pwron1)), and the PSU turns on with mains power. Check both before you rely on a smart plug.

!!!warning "Don't cycle a board that still answers ping"
    A reachable board may still heal itself. One board kept answering ping while refusing remote login for about four minutes, then recovered on its own. Check remote login again after a few minutes first.

## Recovery

1. **Cut mains** (smart plug off, or unplug the PSU).
2. **Keep mains off longer than 30 seconds** — 75 s is the tested default; 5 s is *not* enough.
3. **Restore mains.** The board boots in about 1–2 minutes; the network returns with the mains.
4. Confirm the board answers ping, then log in from another machine.

Tested by: @ebowwa. BC-250, 2026-12-15. 75 s off recovered the board; 5 s off did not.

## Helper script

A gated script that runs the sequence lives in a gist: [board-power-recovery.sh](https://gist.github.com/ebowwa/922e43c03eb5d1f9227b8d7e4e0498bd). It refuses to cycle a board that still answers ping, refuses to cycle blind when its reachability probe cannot run (fail closed), rejects mains-off below 31 s, requires `--yes --reason`, and can wait for the network to come back (`--wifi`). It needs `bash`, `ping` and any `plugctl status|off|on <plug>` wrapper for your smart plug.

## How boards get wedged this hard

One known trigger is forcing GPU clocks on some patched kernels. See the warning under [Manual Frequency and Voltage](power.md#manual-frequency-and-voltage-advanced).
