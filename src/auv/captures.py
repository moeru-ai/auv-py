"""Runner-owned captures. Pixels cross the connection only on explicit request."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Generic, Literal, TypedDict, TypeVar, Unpack

from .api.driver.v1 import capture_pb2 as cap
from .api.driver.v1 import capture_stream_pb2 as streams
from .api.driver.v1 import geometry_pb2 as geo
from .api.driver.v1 import text_recognition_pb2 as text
from .api.driver.v1 import window_pb2 as win
from .api.image.v1 import image_pb2, region_pb2

if TYPE_CHECKING:
    from .driver import Driver


class TextOptions(TypedDict, total=False):
    region: region_pb2.RelativeRect
    screen_region: geo.ScreenRect
    custom_words: Sequence[str]
    recognition_languages: Sequence[str]


Encoding = Literal["jpeg", "png", "webp", "rgba"] | image_pb2.ImageEncoding
_ENCODINGS = {
    "jpeg": image_pb2.IMAGE_ENCODING_JPEG,
    "png": image_pb2.IMAGE_ENCODING_PNG,
    "webp": image_pb2.IMAGE_ENCODING_WEBP,
    "rgba": image_pb2.IMAGE_ENCODING_RGBA,
}

_Response = (
    cap.CaptureWindowResponse
    | cap.CaptureDisplayResponse
    | cap.CaptureDisplayRegionResponse
    | streams.StreamFrame
)
_Raw = TypeVar("_Raw", bound=_Response, covariant=True)


@dataclass(frozen=True, slots=True)
class Capture(Generic[_Raw]):
    """Metadata and a short-lived reference scoped to the originating Runner."""

    _driver: Driver = field(repr=False)
    raw: _Raw

    @property
    def capture(self) -> cap.CapturedFrame:
        return self.raw.capture

    @property
    def ref(self) -> cap.CaptureRef:
        return capture_ref_of(self.capture)

    @property
    def bounds(self) -> geo.ScreenRect:
        return self.capture.bounds

    async def image(
        self,
        *,
        encoding: Encoding = "jpeg",
        max_size: tuple[int, int] | None = None,
        region: region_pb2.RelativeRect | None = None,
        screen_region: geo.ScreenRect | None = None,
    ) -> image_pb2.EncodedImage:
        """Fetch encoded pixels. The Runner crops before fitting inside max_size."""
        if isinstance(encoding, str):
            if encoding not in _ENCODINGS:
                raise ValueError(f"Unsupported image encoding {encoding!r}")
            encoding = _ENCODINGS[encoding]
        return await self._driver.get_image(
            self.ref,
            encoding=encoding,
            max_size=max_size,
            region=region,
            screen_region=screen_region,
        )

    async def recognize_text(self, **options: Unpack[TextOptions]) -> text.RecognizeTextResponse:
        """Run OCR on the stored capture without downloading its pixels."""
        return await self._driver.recognize_text(self.ref, **options)


class WindowCapture(Capture[cap.CaptureWindowResponse]):
    __slots__ = ()

    @property
    def window(self) -> win.Window:
        return self.raw.window


class Frame(Capture[streams.StreamFrame]):
    __slots__ = ()

    @property
    def sequence(self) -> int:
        return self.raw.time.source_sequence

    @property
    def time(self) -> cap.FrameTime:
        return self.raw.time


CaptureTarget = str | cap.CaptureRef | cap.CapturedFrame | _Response | Capture[_Response]


def capture_ref_of(source: CaptureTarget) -> cap.CaptureRef:
    if isinstance(source, str):
        source = cap.CaptureRef(capture_id=source)
    if not isinstance(source, (cap.CaptureRef, cap.CapturedFrame)):
        source = source.capture
    ref = source if isinstance(source, cap.CaptureRef) else source.ref
    if not ref.capture_id:
        raise ValueError("Missing capture reference")
    return ref
