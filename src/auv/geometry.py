"""Logical geometry helpers. Arithmetic preserves the caller's coordinate space."""

from math import isfinite
from typing import Protocol, TypedDict

from .api.driver.v1 import geometry_pb2, window_pb2
from .api.driver.v1.geometry_pb2 import ScreenPoint, ScreenRect


class PointLike(Protocol):
    @property
    def x(self) -> float: ...

    @property
    def y(self) -> float: ...


class RectLike(PointLike, Protocol):
    @property
    def width(self) -> float: ...

    @property
    def height(self) -> float: ...


class _Display(Protocol):
    @property
    def display_id(self) -> str: ...


class _WindowClient(Protocol):
    @property
    def id(self) -> str: ...


class Position:
    """Build a protobuf position with an explicit input coordinate space."""

    @staticmethod
    def screen(x: float, y: float) -> geometry_pb2.Position:
        return geometry_pb2.Position(screen=True, x=x, y=y)

    @staticmethod
    def display(display: str | _Display, x: float, y: float) -> geometry_pb2.Position:
        display_id = display if isinstance(display, str) else display.display_id
        return geometry_pb2.Position(display_id=display_id, x=x, y=y)

    @staticmethod
    def window(
        window: str | window_pb2.Window | window_pb2.WindowRef | _WindowClient,
        x: float,
        y: float,
    ) -> geometry_pb2.Position:
        if isinstance(window, str):
            window_id = window
        elif isinstance(window, window_pb2.Window):
            window_id = window.ref.window_id
        elif isinstance(window, window_pb2.WindowRef):
            window_id = window.window_id
        else:
            window_id = window.id
        if not window_id:
            raise ValueError("Expected a window with a window ID")
        return geometry_pb2.Position(window_id=window_id, x=x, y=y)


Length = float | str


class Edges(TypedDict, total=False):
    left: Length
    right: Length
    top: Length
    bottom: Length
    width: Length
    height: Length


class Insets(TypedDict, total=False):
    left: float
    right: float
    top: float
    bottom: float


def at(rect: RectLike, fx: float, fy: float) -> ScreenPoint:
    """Point at fractional offsets from the top left, with no clamping."""
    return ScreenPoint(x=rect.x + rect.width * fx, y=rect.y + rect.height * fy)


def center(rect: RectLike) -> ScreenPoint:
    return at(rect, 0.5, 0.5)


def contains(rect: RectLike, target: PointLike) -> bool:
    """Include the boundary and require the entire target to lie inside."""
    return (
        target.x >= rect.x
        and target.y >= rect.y
        and target.x + getattr(target, "width", 0) <= rect.x + rect.width
        and target.y + getattr(target, "height", 0) <= rect.y + rect.height
    )


def intersect(a: RectLike, b: RectLike) -> ScreenRect | None:
    """Return the shared area. Touching edges have zero area."""
    x, y = max(a.x, b.x), max(a.y, b.y)
    width = min(a.x + a.width, b.x + b.width) - x
    height = min(a.y + a.height, b.y + b.height) - y
    if width <= 0 or height <= 0:
        return None
    return ScreenRect(x=x, y=y, width=width, height=height)


def above(rect: RectLike, height: float, gap: float = 0) -> ScreenRect:
    return ScreenRect(x=rect.x, y=rect.y - gap - height, width=rect.width, height=height)


def below(rect: RectLike, height: float, gap: float = 0) -> ScreenRect:
    return ScreenRect(x=rect.x, y=rect.y + rect.height + gap, width=rect.width, height=height)


def left_of(rect: RectLike, width: float, gap: float = 0) -> ScreenRect:
    return ScreenRect(x=rect.x - gap - width, y=rect.y, width=width, height=rect.height)


def right_of(rect: RectLike, width: float, gap: float = 0) -> ScreenRect:
    return ScreenRect(x=rect.x + rect.width + gap, y=rect.y, width=width, height=rect.height)


def offset(rect: RectLike, dx: float, dy: float) -> ScreenRect:
    return ScreenRect(x=rect.x + dx, y=rect.y + dy, width=rect.width, height=rect.height)


def inset(rect: RectLike, by: Insets | float) -> ScreenRect:
    """Shrink uniformly or by the individually supplied sides."""
    if not isinstance(by, (int, float)):
        left, right = by.get("left", 0), by.get("right", 0)
        top, bottom = by.get("top", 0), by.get("bottom", 0)
    else:
        left = right = top = bottom = by
    return ScreenRect(
        x=rect.x + left,
        y=rect.y + top,
        width=rect.width - left - right,
        height=rect.height - top - bottom,
    )


def _length(value: Length, total: float) -> float:
    if isinstance(value, str):
        if value.endswith("%"):
            try:
                percent = float(value[:-1])
            except ValueError:
                pass
            else:
                if isfinite(percent):
                    return total * percent / 100
        raise ValueError(f"Expected a number or a percentage such as '25%', got {value!r}")
    return value


def _axis(
    total: float, start: Length | None, end: Length | None, size: Length | None
) -> tuple[float, float]:
    if start is not None and end is not None and size is not None:
        raise ValueError("Specify at most two of start, end and size per axis")
    origin = _length(start, total) if start is not None else 0
    margin = _length(end, total) if end is not None else 0
    if size is None:
        return origin, total - origin - margin
    extent = _length(size, total)
    if end is not None:
        origin = total - margin - extent
    return origin, extent


def region(rect: RectLike, edges: Edges) -> ScreenRect:
    """Place a box using edge offsets and sizes in points or percentages of rect."""
    x, width = _axis(rect.width, edges.get("left"), edges.get("right"), edges.get("width"))
    y, height = _axis(rect.height, edges.get("top"), edges.get("bottom"), edges.get("height"))
    return ScreenRect(x=rect.x + x, y=rect.y + y, width=width, height=height)
