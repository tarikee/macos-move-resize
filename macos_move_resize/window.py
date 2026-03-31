"""
Window discovery via CGWindowList and manipulation via AXUIElement.
"""

import Quartz
from ApplicationServices import (
    AXUIElementCreateApplication,
    AXUIElementCopyAttributeValue,
    AXUIElementSetAttributeValue,
    AXUIElementIsAttributeSettable,
    AXValueCreate,
    AXValueGetValue,
    kAXWindowsAttribute,
    kAXPositionAttribute,
    kAXSizeAttribute,
    kAXValueCGPointType,
    kAXValueCGSizeType,
)


def find_window_at_point(x: float, y: float):
    """
    Returns (pid, bounds_dict) for the frontmost window containing (x, y),
    or (None, None) if no suitable window is found.
    bounds_dict has keys: X, Y, Width, Height.
    """
    options = (
        Quartz.kCGWindowListOptionOnScreenOnly
        | Quartz.kCGWindowListExcludeDesktopElements
    )
    window_list = Quartz.CGWindowListCopyWindowInfo(options, Quartz.kCGNullWindowID)
    if not window_list:
        return None, None

    for win in window_list:
        # Only normal windows (layer 0)
        if win.get("kCGWindowLayer", -1) != 0:
            continue
        # Skip fully transparent windows
        if win.get("kCGWindowAlpha", 0) == 0:
            continue

        bounds = win.get("kCGWindowBounds")
        if not bounds:
            continue

        wx = bounds["X"]
        wy = bounds["Y"]
        ww = bounds["Width"]
        wh = bounds["Height"]

        if wx <= x <= wx + ww and wy <= y <= wy + wh:
            pid = win.get("kCGWindowOwnerPID")
            if pid:
                return pid, bounds

    return None, None


def get_ax_window(pid: int, target_bounds: dict):
    """
    Returns the AXUIElement for the window matching target_bounds under pid,
    or None if not found.
    """
    app_ref = AXUIElementCreateApplication(pid)
    err, windows = AXUIElementCopyAttributeValue(app_ref, kAXWindowsAttribute, None)
    if err or not windows:
        return None

    target_x = target_bounds["X"]
    target_y = target_bounds["Y"]
    target_w = target_bounds["Width"]
    target_h = target_bounds["Height"]

    for win in windows:
        pos = _get_ax_position(win)
        size = _get_ax_size(win)
        if pos is None or size is None:
            continue

        # Allow 2px tolerance for CG vs AX coordinate differences
        if (
            abs(pos.x - target_x) <= 2
            and abs(pos.y - target_y) <= 2
            and abs(size.width - target_w) <= 2
            and abs(size.height - target_h) <= 2
        ):
            return win

    return None


def get_window_frame(ax_window) -> tuple:
    """Returns (x, y, w, h) for the given AX window, or None on failure."""
    pos = _get_ax_position(ax_window)
    size = _get_ax_size(ax_window)
    if pos is None or size is None:
        return None
    return (pos.x, pos.y, size.width, size.height)


def set_window_position(ax_window, x: float, y: float) -> bool:
    point = Quartz.CGPoint(x, y)
    value = AXValueCreate(kAXValueCGPointType, point)
    err = AXUIElementSetAttributeValue(ax_window, kAXPositionAttribute, value)
    return err == 0


def set_window_size(ax_window, w: float, h: float) -> bool:
    size = Quartz.CGSize(w, h)
    value = AXValueCreate(kAXValueCGSizeType, size)
    err = AXUIElementSetAttributeValue(ax_window, kAXSizeAttribute, value)
    return err == 0


def set_window_frame(ax_window, x: float, y: float, w: float, h: float):
    # Set position first, then size (important for top/left edge resizing)
    set_window_position(ax_window, x, y)
    set_window_size(ax_window, w, h)


def is_resizable(ax_window) -> bool:
    err, settable = AXUIElementIsAttributeSettable(ax_window, kAXSizeAttribute, None)
    return err == 0 and bool(settable)


# ── Internal helpers ──────────────────────────────────────────────────────────

def _get_ax_position(ax_window):
    err, value = AXUIElementCopyAttributeValue(ax_window, kAXPositionAttribute, None)
    if err or value is None:
        return None
    ok, point = AXValueGetValue(value, kAXValueCGPointType, None)
    return point if ok else None


def _get_ax_size(ax_window):
    err, value = AXUIElementCopyAttributeValue(ax_window, kAXSizeAttribute, None)
    if err or value is None:
        return None
    ok, size = AXValueGetValue(value, kAXValueCGSizeType, None)
    return size if ok else None
