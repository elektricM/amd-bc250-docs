# Power-Cycle Recovery (WiFi power-cycle)

A BC-250 can wedge so hard the network is gone entirely: remote login dead, ping dead, no console attached. A GPU crash takes the whole system down and the driver cannot reset a crashed GPU without taking the system down (see [GPU-related system crashes](../troubleshooting/stability.md#gpu-related-system-crashes)), so there is sometimes nothing left to fix from inside the OS.

The cure that works: cut mains power with a remote-controlled smart plug, keep it off for **more than 30 seconds**, and restore it. The board's network comes back with the mains — no monitor, keyboard or physical access needed.

The tool that runs this sequence with guard rails is a single self-contained shell script; the complete source is in [The tool](#the-tool) below.

!!!warning "Cycling a live board is the wrong move"
    A board that still answers ping may heal on its own. In one incident, a board kept answering ping while remote login refused every handshake for four minutes — and then it recovered without a power cycle. That is why the tool refuses to cycle a reachable board unless you pass `--force`: wait a few minutes and check remote login again first.

## The confirmed sequence

1. **Cut mains** (smart plug OFF).
2. **Keep mains off longer than 30 seconds** — 75 seconds is the tested default. Five seconds is *not* enough to recover the board.
3. **Restore mains.** The board boots in about 1–2 minutes; its network returns with the mains.
4. Confirm the board answers ping again, then log in from another machine.

## The gating rules, and why

| Gate | Why |
| --- | --- |
| Requires `--yes` and `--reason` | A mains cut is a last resort, not a reflex; the reason becomes your audit trail. |
| Refuses while the board answers ping (unless `--force`) | A reachable board may still heal itself; cycling it can throw away a self-recovery. |
| Refuses when the probe cannot run (unless `--force`) | **Fail closed.** A probe that cannot run must never be read as "board is down". |
| Refuses mains-off below 31 s (unless `--force`) | 5 s off does not recover the board; only longer than 30 s does. |
| 5 s abort window after the checks | Ctrl-C still cancels once the pre-flight checks pass. |

### Fail closed: never cycle blind

The strictest rule: a cycle is only allowed after a **successful probe that says the board is down**. If the probe itself cannot run — no `ping` binary, or `BOARD_HOST` unset — the tool refuses. It does not assume the board is unreachable.

This rule is written from an incident: a broken reachability probe would have reported "board is down" and cut mains on a board that was alive and answering. Fail closed means an unavailable probe refuses the cycle exactly like a board that answers. If you genuinely must cycle blind, `--force` exists for that — and the refusal message says so.

## The tool

Save the script below as `~/.local/bin/board-power-recovery` and make it executable:

```bash
chmod +x ~/.local/bin/board-power-recovery
```

It needs nothing but `bash`, `ping` and your plug control command.

```bash
#!/usr/bin/env bash
# board-power-recovery — gated mains power-cycle for a wedged BC-250 board.
#
# The "WiFi power-cycle": a BC-250 can wedge so hard it stops answering on the
# network entirely (remote login dead, ping dead, no console). Cutting mains
# through a remote-controlled smart plug, waiting, and restoring power brings
# the board back — its network comes back with the mains, no monitor or
# keyboard needed.
#
# Why the gates exist:
#   * A board that answers ping may still heal itself. In one incident a board
#     kept answering ping while remote login refused every handshake for four
#     minutes — then it recovered on its own. Power-cycling it would have been
#     the wrong move, so this tool REFUSES while the board still answers
#     unless you pass --force.
#   * FAIL CLOSED: a reachability probe that cannot run (ping missing,
#     BOARD_HOST unset) is treated like a board that answers — the cycle is
#     refused rather than run blind. A cycle is only ever allowed after a
#     successful probe that says the board is DOWN.
#   * Mains-off time must exceed 30 s (5 s off does not recover the board);
#     the default is 75 s and shorter values are refused unless --force.
#   * A cycle requires --yes and --reason, then gives a 5 s abort window.
#
# Exit codes: 0 ok, 2 bad usage, 3 refused (board up, or probe could not run),
#             4 plug control failed, 5 board did not come back within the wait.
set -euo pipefail

PLUG_CMD="${PLUG_CMD:-${PLUGCTL_BIN:-plugctl}}"  # plug control command: status|off|on <plug>
PLUG="${PLUG:-bc-250}"                            # plug name/alias
BOARD_HOST="${BOARD_HOST:-}"                      # address the board answers on (for probes)
OFF_SECS="${OFF_SECS:-75}"                        # mains-off time; must exceed 30
WIFI_WAIT="${WIFI_WAIT:-300}"                     # --wifi: max wait for the board's network return

usage() {
    cat <<'USAGE'
board-power-recovery — gated mains power-cycle for a wedged BC-250 board (the "WiFi powercycle")

Usage:
  board-power-recovery --status
  board-power-recovery --yes --reason "board wedged, GPU hang" [--off-secs 75] [--force]
  board-power-recovery --yes --reason "network gone after a hang" --wifi [--wifi-wait 300]

Gating:
  * --status is read-only and needs nothing;
  * a cycle requires --yes AND --reason;
  * it REFUSES while the board still answers ping unless --force
    (a reachable board may still heal itself — cycling is the wrong move);
  * it refuses to cycle blind: if the reachability probe cannot run, it stops
    (pass --force to override, at your own risk);
  * mains-off time below 31 s is refused unless --force (5 s does not recover);
  * a 5 s abort window after the pre-flight checks (Ctrl-C cancels).

--wifi: after power-on, poll the board on the network until it answers and
report the total downtime (the board's network returns with the mains).

Env:
  BOARD_HOST   address used for reachability probes; required for a cycle.
               Unset means the probe cannot run, which refuses — fail closed.
  PLUG         plug name/alias (default: bc-250)
  PLUG_CMD     plug control command taking `status|off|on <plug>`
               (default: plugctl; PLUGCTL_BIN is accepted as an alias)

Exit codes: 0 ok, 2 bad usage, 3 refused (board up or probe could not run),
4 plug control failed, 5 board did not come back within the wait.
USAGE
}

# Reachability probe: exit 0 = board up, 1 = board down, 2 = probe itself
# unavailable. Self-contained ON PURPOSE: a missing tool or an unset address
# must degrade to "refuse", never to "board is down, cycle away".
board_up() {
    [ -n "$1" ] || return 2
    command -v ping >/dev/null 2>&1 || return 2
    ping -c 1 -w 2 "$1" >/dev/null 2>&1
}

die_usage() {
    echo "refusing: $*" >&2
    usage >&2
    exit 2
}

main() {
    if [ "${1:-}" = "--status" ]; then
        command -v "$PLUG_CMD" >/dev/null 2>&1 ||
            { echo "plug command '$PLUG_CMD' not found (set PLUG_CMD)" >&2; exit 4; }
        exec "$PLUG_CMD" status "$PLUG"
    fi

    local YES=0 FORCE=0 WIFI=0 REASON=""
    while [ $# -gt 0 ]; do
        case "$1" in
            --yes) YES=1 ;;
            --force) FORCE=1 ;;
            --wifi) WIFI=1 ;;
            --reason) [ -n "${2:-}" ] || die_usage "--reason needs a value"; REASON="$2"; shift ;;
            --off-secs) [ -n "${2:-}" ] || die_usage "--off-secs needs a value"; OFF_SECS="$2"; shift ;;
            --wifi-wait) [ -n "${2:-}" ] || die_usage "--wifi-wait needs a value"; WIFI_WAIT="$2"; shift ;;
            -h|--help) usage; return 0 ;;
            *) die_usage "unknown argument: $1" ;;
        esac
        shift
    done

    command -v "$PLUG_CMD" >/dev/null 2>&1 ||
        { echo "plug command '$PLUG_CMD' not found on PATH (set PLUG_CMD)" >&2; exit 4; }
    [ "$YES" = 1 ] || { echo "refusing: a power cycle needs --yes (and --reason)" >&2; exit 2; }
    [ -n "$REASON" ] || { echo "refusing: a power cycle needs --reason" >&2; exit 2; }
    [ "$OFF_SECS" -eq "$OFF_SECS" ] 2>/dev/null || die_usage "--off-secs must be a number"
    [ "$WIFI_WAIT" -eq "$WIFI_WAIT" ] 2>/dev/null || die_usage "--wifi-wait must be a number"
    [ "$OFF_SECS" -ge 31 ] || [ "$FORCE" = 1 ] ||
        { echo "refusing: mains-off must exceed 30 s ($OFF_SECS s given) — 5 s does not recover the board; pass --force to override" >&2; exit 2; }

    # Post-cycle verification is the whole point of --wifi; it cannot be forced past.
    if [ "$WIFI" = 1 ]; then
        [ -n "$BOARD_HOST" ] ||
            { echo "refusing: --wifi needs BOARD_HOST set (nothing to poll after power-on)" >&2; exit 2; }
    fi

    # FAIL CLOSED: only a *successful probe saying the board is down* allows a
    # cycle. A probe that cannot run refuses just like a board that answers.
    local probe_rc=0
    board_up "$BOARD_HOST" || probe_rc=$?
    if [ "$probe_rc" -eq 2 ] && [ "$FORCE" != 1 ]; then
        echo "refusing: reachability probe could not run (ping missing or BOARD_HOST unset) — refusing to cycle blind (pass --force to override)" >&2
        exit 3
    fi
    if [ "$probe_rc" -eq 0 ] && [ "$FORCE" != 1 ]; then
        echo "refusing: board answers on $BOARD_HOST — a power cycle may be the wrong move (a reachable board may still heal itself). Check remote login, wait a few minutes, or pass --force." >&2
        exit 3
    fi

    echo "power-cycling plug '$PLUG' in 5 s (reason: $REASON) — Ctrl-C to abort"
    sleep 5

    if ! "$PLUG_CMD" off "$PLUG"; then echo "plug OFF failed" >&2; exit 4; fi
    echo "mains OFF; waiting ${OFF_SECS}s (>30 s is required — 5 s does not recover)"
    local remaining=$OFF_SECS
    while [ "$remaining" -gt 0 ]; do
        local chunk=$((remaining > 15 ? 15 : remaining))
        printf '  %3ds remaining\r' "$remaining"
        sleep "$chunk"
        remaining=$((remaining - chunk))
    done
    echo

    if ! "$PLUG_CMD" on "$PLUG"; then
        echo "plug ON failed — the board has no power; GO CHECK THE PLUG PHYSICALLY" >&2
        exit 4
    fi
    local t0
    t0=$(date +%s)
    echo "mains ON at $(date '+%H:%M:%S')"

    if [ "$WIFI" = 1 ]; then
        printf 'waiting up to %ss for %s to answer: ' "$WIFI_WAIT" "$BOARD_HOST"
        while true; do
            if board_up "$BOARD_HOST"; then
                echo " back after $(( $(date +%s) - t0 ))s — the board's network returned with the mains"
                return 0
            fi
            if [ $(( $(date +%s) - t0 )) -ge "$WIFI_WAIT" ]; then
                echo " TIMEOUT — board not back in ${WIFI_WAIT}s; check the plug and the network" >&2
                exit 5
            fi
            printf '.'
            sleep 10
        done
    fi
    echo "done (board boot takes ~1-2 min; verify it answers ping, then log in from another machine)"
}

main "$@"
```

## Setup

Configure the tool through environment variables:

```bash
# The plug control command: anything that maps `status|off|on <plug-name>`.
# For a smart plug such as a Kasa device, a tiny wrapper script works.
export PLUG_CMD="$HOME/.local/bin/plugctl"

# The plug name/alias as known by the plug command (default: bc-250).
export PLUG=bc-250

# The address your board answers on (mDNS name, /etc/hosts entry, ...).
export BOARD_HOST=bc250.local
```

!!!tip "Export these in your shell profile"
    These values only change when your hardware setup changes, so `~/.bashrc` works well.

## Usage

Check the plug without touching anything:

```bash
board-power-recovery --status
```

Cycle a wedged board (the tool probes reachability first, then gives you 5 s to abort):

```bash
board-power-recovery --yes --reason "board wedged, GPU hang"
```

Cycle and wait for the board's network to return, reporting the total downtime:

```bash
board-power-recovery --yes --reason "network gone after a hang" --wifi
```

The `--wifi` wait prints `back after NNs` when the board answers again, or exits with code 5 if it does not come back within `--wifi-wait` (default 300 s).

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Success. |
| 2 | Bad usage (missing `--yes`/`--reason`, bad numbers, `--wifi` without `BOARD_HOST`). |
| 3 | Refused: the board answers ping, or the probe could not run (fail closed). `--force` overrides, at your own risk. |
| 4 | Plug control failed (command missing, or OFF/ON failed — check the plug physically). |
| 5 | The board did not come back within the `--wifi` wait. |

## How boards get wedged this hard

One known trigger on gfx1013: forcing GPU clocks through sysfs (`power_dpm_force_performance_level=high`, or writing a clock to `pp_dpm_sclk`) hangs the whole board and needs a mains cycle to recover — see the warning in [Manual Frequency and Voltage](power.md#manual-frequency-and-voltage-advanced). Set clocks through the governor instead.
