"""
Entry point: permissions check, CLI args, event tap setup, run loop.
"""

import argparse
import signal
import sys

import Quartz
from ApplicationServices import AXIsProcessTrusted, AXIsProcessTrustedWithOptions

from macos_move_resize.config import MODIFIER_KEYS, DEFAULT_MODIFIER
from macos_move_resize.event_tap import create_event_tap


def _check_accessibility():
    if AXIsProcessTrusted():
        return True
    # Prompt the user to grant permission
    AXIsProcessTrustedWithOptions({"AXTrustedCheckOptionPrompt": True})
    print(
        "\nAccessibility permission required.\n"
        "Grant it to your terminal in:\n"
        "  System Settings → Privacy & Security → Accessibility\n"
        "Then re-run the program.",
        file=sys.stderr,
    )
    return False


def main():
    parser = argparse.ArgumentParser(
        description="Move and resize macOS windows with modifier + mouse drag."
    )
    parser.add_argument(
        "--modifier",
        choices=list(MODIFIER_KEYS.keys()),
        default=DEFAULT_MODIFIER,
        help=f"Modifier key to hold (default: {DEFAULT_MODIFIER})",
    )
    args = parser.parse_args()

    if not _check_accessibility():
        sys.exit(1)

    modifier_mask = MODIFIER_KEYS[args.modifier]

    tap = create_event_tap(modifier_mask)

    def _shutdown(signum, frame):
        Quartz.CGEventTapEnable(tap, False)
        Quartz.CFRunLoopStop(Quartz.CFRunLoopGetCurrent())

    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    mod_name = args.modifier.upper()
    print(f"Running — hold {mod_name} + left-drag to move, {mod_name} + right-drag to resize.")
    print("Press Ctrl+C to quit.")

    Quartz.CFRunLoopRun()
