"""
CGEventTap setup and callback — the core of the tool.
Intercepts modifier+mouse events to move/resize windows.
"""

import Quartz
from macos_move_resize import window as win_api
from macos_move_resize.resize import determine_resize_edges, compute_new_frame


class _DragState:
    def __init__(self):
        self.reset()

    def reset(self):
        self.active = False
        self.mode = ""            # "move" or "resize"
        self.ax_window = None
        self.start_cursor = (0.0, 0.0)
        self.start_frame = (0.0, 0.0, 0.0, 0.0)  # x, y, w, h
        self.resize_edges = (False, False, False, False)  # left, right, top, bottom


_state = _DragState()
_tap_ref = None


def _callback(proxy, event_type, event, refcon):
    # Re-enable tap if the OS disabled it due to timeout or user switch
    if event_type in (
        Quartz.kCGEventTapDisabledByTimeout,
        Quartz.kCGEventTapDisabledByUserInput,
    ):
        if _tap_ref is not None:
            Quartz.CGEventTapEnable(_tap_ref, True)
        return event

    modifier_mask = refcon
    flags = Quartz.CGEventGetFlags(event)
    modifier_held = (flags & modifier_mask) == modifier_mask

    loc = Quartz.CGEventGetLocation(event)
    cx, cy = loc.x, loc.y

    # ── Mouse down ────────────────────────────────────────────────────────────
    if event_type in (Quartz.kCGEventLeftMouseDown, Quartz.kCGEventRightMouseDown):
        if not modifier_held:
            return event

        pid, bounds = win_api.find_window_at_point(cx, cy)
        if pid is None:
            return event

        ax_win = win_api.get_ax_window(pid, bounds)
        if ax_win is None:
            return event

        frame = win_api.get_window_frame(ax_win)
        if frame is None:
            return event

        _state.active = True
        _state.ax_window = ax_win
        _state.start_cursor = (cx, cy)
        _state.start_frame = frame

        if event_type == Quartz.kCGEventLeftMouseDown:
            _state.mode = "move"
        else:
            if win_api.is_resizable(ax_win):
                _state.mode = "resize"
                _state.resize_edges = determine_resize_edges(
                    cx, cy, frame[0], frame[1], frame[2], frame[3]
                )
            else:
                _state.mode = "move"

        return None  # Suppress the event

    # ── Mouse dragged ─────────────────────────────────────────────────────────
    if event_type in (
        Quartz.kCGEventLeftMouseDragged,
        Quartz.kCGEventRightMouseDragged,
    ):
        if not _state.active:
            return event

        dx = cx - _state.start_cursor[0]
        dy = cy - _state.start_cursor[1]
        ox, oy, ow, oh = _state.start_frame

        if _state.mode == "move":
            win_api.set_window_position(_state.ax_window, ox + dx, oy + dy)
        else:
            left, right, top, bottom = _state.resize_edges
            nx, ny, nw, nh = compute_new_frame(
                dx, dy, ox, oy, ow, oh, left, right, top, bottom
            )
            win_api.set_window_frame(_state.ax_window, nx, ny, nw, nh)

        return None  # Suppress

    # ── Mouse up ──────────────────────────────────────────────────────────────
    if event_type in (Quartz.kCGEventLeftMouseUp, Quartz.kCGEventRightMouseUp):
        if _state.active:
            _state.reset()
            return None  # Suppress the up event that ends the drag

    return event


def create_event_tap(modifier_mask: int):
    """
    Creates and returns the CGEventTap. Raises RuntimeError if it fails
    (usually means Accessibility permission hasn't been granted).
    """
    global _tap_ref

    event_mask = (
        Quartz.CGEventMaskBit(Quartz.kCGEventLeftMouseDown)
        | Quartz.CGEventMaskBit(Quartz.kCGEventLeftMouseDragged)
        | Quartz.CGEventMaskBit(Quartz.kCGEventLeftMouseUp)
        | Quartz.CGEventMaskBit(Quartz.kCGEventRightMouseDown)
        | Quartz.CGEventMaskBit(Quartz.kCGEventRightMouseDragged)
        | Quartz.CGEventMaskBit(Quartz.kCGEventRightMouseUp)
    )

    tap = Quartz.CGEventTapCreate(
        Quartz.kCGSessionEventTap,
        Quartz.kCGHeadInsertEventTap,
        Quartz.kCGEventTapOptionDefault,
        event_mask,
        _callback,
        modifier_mask,
    )

    if tap is None:
        raise RuntimeError(
            "Failed to create event tap.\n"
            "Grant Accessibility permission to your terminal in:\n"
            "  System Settings → Privacy & Security → Accessibility"
        )

    _tap_ref = tap

    source = Quartz.CFMachPortCreateRunLoopSource(None, tap, 0)
    Quartz.CFRunLoopAddSource(
        Quartz.CFRunLoopGetCurrent(), source, Quartz.kCFRunLoopCommonModes
    )
    Quartz.CGEventTapEnable(tap, True)

    return tap
