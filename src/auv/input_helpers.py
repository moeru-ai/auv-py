"""Parse key chords and preserve native delivery evidence from gRPC failures."""

import re

from google.protobuf.message import DecodeError
from google.rpc.status_pb2 import Status
from grpc import StatusCode, aio

from .api.driver.v1 import input_pb2 as pb


def split_key_combination(combination: str) -> list[str]:
    """Split a chord on plus signs while preserving a final literal plus in cmd++."""
    return [part.strip() for part in re.split(r"\+(?=.)", combination) if part.strip()]


def rpc_status(error: object) -> Status | None:
    """Accept a single rich status consistent with the transport code and message."""
    if not isinstance(error, aio.AioRpcError) or error.code() == StatusCode.OK:
        return None
    trailers = error.trailing_metadata() or ()
    values = [data for key, data in trailers if key == "grpc-status-details-bin"]
    if len(values) != 1 or not isinstance(values[0], bytes):
        return None
    try:
        status = Status.FromString(values[0])
    except DecodeError:
        return None
    if status.code != error.code().value[0] or status.message != error.details():
        return None
    return status


def input_action_progress(error: object) -> pb.InputActionFailure | None:
    """Read WhichOneof('progress') on the receipt. None means delivery is unknown."""
    status = rpc_status(error)
    if status is None:
        return None
    failure = pb.InputActionFailure()
    url = f"type.googleapis.com/{failure.DESCRIPTOR.full_name}"
    matches = [detail for detail in status.details if detail.type_url == url]
    if len(matches) != 1:
        return None
    try:
        if not matches[0].Unpack(failure):
            return None
    except DecodeError:
        return None

    progress = failure.WhichOneof("progress")
    if progress == "not_delivered":
        return failure
    if progress not in ("submitted", "delivery_uncertain"):
        return None

    action = failure.submitted if progress == "submitted" else failure.delivery_uncertain
    paths = set(pb.InputDeliveryPath.values()) - {pb.INPUT_DELIVERY_PATH_UNSPECIFIED}
    selected = action.selected_path
    if (
        action.verified
        or selected not in paths
        or selected in (pb.INPUT_DELIVERY_PATH_NOOP, pb.INPUT_DELIVERY_PATH_UNSUPPORTED)
    ):
        return None
    levels = set(pb.DisturbanceLevel.values()) - {pb.DISTURBANCE_LEVEL_UNSPECIFIED}
    if any(
        level not in levels
        for level in (
            action.mouse_disturbance,
            action.focus_disturbance,
            action.clipboard_disturbance,
        )
    ):
        return None
    for attempt in action.attempts:
        if attempt.path not in paths or (attempt.succeeded and attempt.path != selected):
            return None
    if not action.attempts:
        return None
    last = action.attempts[-1]
    if last.path != selected or last.succeeded != (progress == "submitted"):
        return None
    return failure
