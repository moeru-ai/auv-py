from google.protobuf import descriptor_pool

from auv.api.driver.v1 import geometry_pb2
from auv.api.runtime.v1 import runner_pb2
from auv.schema import protobuf_json_schema


def test_positions_allow_at_most_one_coordinate_space() -> None:
    schema = protobuf_json_schema(geometry_pb2.DESCRIPTOR.message_types_by_name["Position"])
    assert schema["$ref"] == "#/$defs/auv.api.driver.v1.Position"
    position = schema["$defs"]["auv.api.driver.v1.Position"]
    assert position["additionalProperties"] is False
    assert position["properties"]["x"]["anyOf"] == [
        {"type": "number"},
        {"type": "string", "enum": ["NaN", "Infinity", "-Infinity"]},
    ]
    spaces = [{"required": [key]} for key in ("screen", "displayId", "windowId")]
    assert position["allOf"] == [{"oneOf": [*spaces, {"not": {"anyOf": spaces}}]}]


def test_runner_fields_use_protojson_names_and_encoding() -> None:
    schema = protobuf_json_schema(runner_pb2.DESCRIPTOR.message_types_by_name["Runner"])
    runner = schema["$defs"]["auv.api.runtime.v1.Runner"]
    fields = runner["properties"]
    assert "allOf" not in runner
    assert fields["createdAt"] == {"type": "string", "format": "date-time"}
    assert fields["activeOperations"] == {"type": "string", "pattern": "^[0-9]+$"}
    assert fields["phase"]["type"] == "string"
    assert "RUNNER_PHASE_READY" in fields["phase"]["enum"]
    assert fields["labels"] == {"type": "object", "additionalProperties": {"type": "string"}}
    assert fields["ref"] == {"$ref": "#/$defs/auv.api.runtime.v1.RunnerRef"}
    assert "auv.api.runtime.v1.RunnerRef" in schema["$defs"]


def test_recursive_descriptor_lists_refer_back_to_the_definition() -> None:
    name = "google.protobuf.DescriptorProto"
    message = descriptor_pool.Default().FindMessageTypeByName(name)
    schema = protobuf_json_schema(message)
    fields = schema["$defs"][name]["properties"]
    assert fields["nestedType"] == {"type": "array", "items": {"$ref": schema["$ref"]}}
