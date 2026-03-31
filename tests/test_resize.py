"""Unit tests for resize geometry — no OS dependencies."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# Stub out the Quartz/ApplicationServices imports so tests run without pyobjc
import types

for mod_name in ["Quartz", "ApplicationServices"]:
    sys.modules.setdefault(mod_name, types.ModuleType(mod_name))

# Stub config constants used by resize.py
import macos_move_resize.config as _cfg
_cfg.EDGE_THRESHOLD = 0.3
_cfg.MIN_WINDOW_SIZE = (50, 50)

from macos_move_resize.resize import determine_resize_edges, compute_new_frame


# Window: x=100, y=100, w=400, h=300
WIN = (100, 100, 400, 300)

def edges(cx, cy):
    return determine_resize_edges(cx, cy, *WIN)


class TestDetermineResizeEdges:
    def test_top_left_corner(self):
        assert edges(110, 110) == (True, False, True, False)

    def test_top_right_corner(self):
        assert edges(490, 110) == (False, True, True, False)

    def test_bottom_left_corner(self):
        assert edges(110, 390) == (True, False, False, True)

    def test_bottom_right_corner(self):
        assert edges(490, 390) == (False, True, False, True)

    def test_left_edge_midpoint(self):
        l, r, t, b = edges(110, 250)
        assert l and not r

    def test_right_edge_midpoint(self):
        l, r, t, b = edges(490, 250)
        assert r and not l

    def test_top_edge_midpoint(self):
        l, r, t, b = edges(300, 110)
        assert t and not b

    def test_bottom_edge_midpoint(self):
        l, r, t, b = edges(300, 390)
        assert b and not t

    def test_dead_center_picks_a_corner(self):
        l, r, t, b = edges(300, 250)
        # Dead center: should pick nearest corner (one of each axis)
        assert (l or r) and (t or b)
        assert not (l and r)
        assert not (t and b)


class TestComputeNewFrame:
    def test_move_right_edge(self):
        nx, ny, nw, nh = compute_new_frame(50, 0, 0, 0, 400, 300, False, True, False, False)
        assert nw == 450 and nx == 0

    def test_move_left_edge(self):
        nx, ny, nw, nh = compute_new_frame(50, 0, 0, 0, 400, 300, True, False, False, False)
        assert nx == 50 and nw == 350

    def test_move_bottom_edge(self):
        nx, ny, nw, nh = compute_new_frame(0, 50, 0, 0, 400, 300, False, False, False, True)
        assert nh == 350 and ny == 0

    def test_move_top_edge(self):
        nx, ny, nw, nh = compute_new_frame(0, 50, 0, 0, 400, 300, False, False, True, False)
        assert ny == 50 and nh == 250

    def test_min_width_clamped_right(self):
        nx, ny, nw, nh = compute_new_frame(-400, 0, 0, 0, 400, 300, False, True, False, False)
        assert nw == 50

    def test_min_width_clamped_left(self):
        nx, ny, nw, nh = compute_new_frame(400, 0, 0, 0, 400, 300, True, False, False, False)
        assert nw == 50

    def test_bottom_right_corner(self):
        nx, ny, nw, nh = compute_new_frame(20, 30, 100, 100, 400, 300, False, True, False, True)
        assert nw == 420 and nh == 330 and nx == 100 and ny == 100
