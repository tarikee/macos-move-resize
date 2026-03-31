"""
Pure geometry for resize direction and frame computation.
No OS dependencies — fully unit-testable.
"""

from macos_move_resize.config import EDGE_THRESHOLD, MIN_WINDOW_SIZE


def determine_resize_edges(
    cursor_x: float,
    cursor_y: float,
    win_x: float,
    win_y: float,
    win_w: float,
    win_h: float,
    threshold: float = EDGE_THRESHOLD,
) -> tuple:
    """
    Returns (left, right, top, bottom) booleans indicating which edges
    to resize from, based on cursor position within the window.
    """
    if win_w <= 0 or win_h <= 0:
        return (False, True, False, True)

    rel_x = (cursor_x - win_x) / win_w
    rel_y = (cursor_y - win_y) / win_h

    left = rel_x < threshold
    right = rel_x > (1.0 - threshold)
    top = rel_y < threshold
    bottom = rel_y > (1.0 - threshold)

    # If cursor is dead center (no edge zone hit), pick nearest corner
    if not (left or right or top or bottom):
        left = rel_x < 0.5
        right = not left
        top = rel_y < 0.5
        bottom = not top

    return (left, right, top, bottom)


def compute_new_frame(
    dx: float,
    dy: float,
    orig_x: float,
    orig_y: float,
    orig_w: float,
    orig_h: float,
    left: bool,
    right: bool,
    top: bool,
    bottom: bool,
    min_w: float = MIN_WINDOW_SIZE[0],
    min_h: float = MIN_WINDOW_SIZE[1],
) -> tuple:
    """
    Given a drag delta and which edges are active, compute the new frame.
    Returns (new_x, new_y, new_w, new_h).
    """
    new_x, new_y, new_w, new_h = orig_x, orig_y, orig_w, orig_h

    if right:
        new_w = max(min_w, orig_w + dx)
    if left:
        candidate_w = orig_w - dx
        if candidate_w >= min_w:
            new_x = orig_x + dx
            new_w = candidate_w
        else:
            new_x = orig_x + (orig_w - min_w)
            new_w = min_w

    if bottom:
        new_h = max(min_h, orig_h + dy)
    if top:
        candidate_h = orig_h - dy
        if candidate_h >= min_h:
            new_y = orig_y + dy
            new_h = candidate_h
        else:
            new_y = orig_y + (orig_h - min_h)
            new_h = min_h

    return (new_x, new_y, new_w, new_h)
