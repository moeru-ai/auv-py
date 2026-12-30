import pytest

from auv.api.driver.v1.geometry_pb2 import ScreenPoint, ScreenRect
from auv.api.driver.v1.window_pb2 import Window, WindowRef
from auv.geometry import (
    Position,
    above,
    at,
    below,
    center,
    contains,
    inset,
    intersect,
    left_of,
    offset,
    region,
    right_of,
)


def test_coordinate_spaces() -> None:
    screen = Position.screen(-5, 0.5)
    assert screen.WhichOneof("coordinate_space") == "screen"
    assert (screen.x, screen.y) == (-5, 0.5)
    assert Position.display("monitor", 1, 2).display_id == "monitor"
    ref = WindowRef(window_id="win")
    assert Position.window(Window(ref=ref), 2, 3) == Position.window(ref, 2, 3)
    assert Position.window("win", 2, 3).window_id == "win"
    with pytest.raises(ValueError, match="window ID"):
        Position.window(Window(), 0, 0)


frame = ScreenRect(x=100, y=50, width=800, height=600)


def test_boundary_and_overlap() -> None:
    assert center(frame) == ScreenPoint(x=500, y=350)
    assert at(frame, 1.25, 0) == ScreenPoint(x=1100, y=50)
    assert contains(frame, at(frame, 1, 1))
    assert contains(frame, frame)
    other = ScreenRect(x=850, y=50, width=80, height=20)
    assert not contains(frame, other)
    assert intersect(frame, other) == ScreenRect(x=850, y=50, width=50, height=20)
    assert intersect(frame, offset(other, 50, 0)) is None


def test_neighbors_and_insets() -> None:
    assert above(frame, 10, 5) == ScreenRect(x=100, y=35, width=800, height=10)
    assert below(frame, 10, 5) == ScreenRect(x=100, y=655, width=800, height=10)
    assert left_of(frame, 10, 5) == ScreenRect(x=85, y=50, width=10, height=600)
    assert right_of(frame, 10, 5) == ScreenRect(x=905, y=50, width=10, height=600)
    assert inset(frame, 10) == ScreenRect(x=110, y=60, width=780, height=580)
    assert inset(frame, {"left": 5, "bottom": 10}) == ScreenRect(x=105, y=50, width=795, height=590)


def test_regions() -> None:
    assert region(frame, {}) == frame
    assert region(frame, {"height": 80, "top": "10%"}) == ScreenRect(
        x=100, y=110, width=800, height=80
    )
    assert region(frame, {"right": 100, "width": "25%"}) == ScreenRect(
        x=600, y=50, width=200, height=600
    )
    with pytest.raises(ValueError, match="at most two"):
        region(frame, {"left": 0, "right": 0, "width": 10})
    with pytest.raises(ValueError, match="percentage"):
        region(frame, {"top": "10px"})
