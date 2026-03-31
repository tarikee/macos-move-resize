from Quartz import (
    kCGEventFlagMaskCommand,
    kCGEventFlagMaskAlternate,
    kCGEventFlagMaskControl,
    kCGEventFlagMaskShift,
)

MODIFIER_KEYS = {
    "cmd": kCGEventFlagMaskCommand,
    "alt": kCGEventFlagMaskAlternate,
    "ctrl": kCGEventFlagMaskControl,
    "shift": kCGEventFlagMaskShift,
}

DEFAULT_MODIFIER = "alt"

# Fraction of window width/height defining the edge resize zone.
# Cursor within outer 30% of an edge activates that edge for resize.
EDGE_THRESHOLD = 0.3

MIN_WINDOW_SIZE = (50, 50)
