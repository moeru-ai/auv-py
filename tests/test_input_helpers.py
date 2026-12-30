from google.rpc.status_pb2 import Status
from grpc import StatusCode, aio

from auv.api.driver.v1 import input_pb2 as pb
from auv.input_helpers import input_action_progress, split_key_combination


def test_key_combinations() -> None:
    assert split_key_combination("cmd++") == ["cmd", "+"]
    assert split_key_combination(" cmd + shift + z ") == ["cmd", "shift", "z"]
    assert split_key_combination("++") == ["+"]
    assert split_key_combination("return") == ["return"]


def error(
    *receipts: pb.InputActionFailure, code: int = 13, message: str = "failed"
) -> aio.AioRpcError:
    status = Status(code=code, message=message)
    for receipt in receipts:
        status.details.add().Pack(receipt)
    return aio.AioRpcError(
        StatusCode.INTERNAL,
        trailing_metadata=aio.Metadata(("grpc-status-details-bin", status.SerializeToString())),
        details="failed",
    )


def test_status_consistency() -> None:
    absent = pb.InputActionFailure(not_delivered={})
    assert input_action_progress(error(absent)) == absent
    assert input_action_progress(error(absent, absent)) is None
    assert input_action_progress(error(absent, code=2)) is None
    assert input_action_progress(error(absent, message="other")) is None
    assert input_action_progress(error(pb.InputActionFailure())) is None
    assert input_action_progress(error()) is None
    assert input_action_progress(ValueError()) is None
    malformed = aio.AioRpcError(
        StatusCode.INTERNAL, trailing_metadata=aio.Metadata(("grpc-status-details-bin", b"\xff"))
    )
    assert input_action_progress(malformed) is None


def test_progress_requires_consistent_delivery_evidence() -> None:
    path = pb.INPUT_DELIVERY_PATH_AX_FOCUS
    action = pb.InputActionResult(
        selected_path=path,
        attempts=[pb.InputAttempt(path=path, succeeded=True)],
        mouse_disturbance=pb.DISTURBANCE_LEVEL_NONE,
        focus_disturbance=pb.DISTURBANCE_LEVEL_FOREGROUND,
        clipboard_disturbance=pb.DISTURBANCE_LEVEL_NONE,
    )
    submitted = pb.InputActionFailure(submitted=action)
    assert input_action_progress(error(submitted)) == submitted
    assert input_action_progress(error(pb.InputActionFailure(delivery_uncertain=action))) is None
    action.attempts[-1].succeeded = False
    uncertain = pb.InputActionFailure(delivery_uncertain=action)
    assert input_action_progress(error(uncertain)) == uncertain
    assert input_action_progress(error(pb.InputActionFailure(submitted=action))) is None
    submitted.submitted.verified = True
    assert input_action_progress(error(submitted)) is None
    uncertain.delivery_uncertain.ClearField("mouse_disturbance")
    assert input_action_progress(error(uncertain)) is None
    action.ClearField("attempts")
    assert input_action_progress(error(pb.InputActionFailure(delivery_uncertain=action))) is None
