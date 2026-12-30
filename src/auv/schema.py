"""JSON Schema projection of ProtoJSON values, matching the AUV JS SDK."""

from typing import Any

from google.protobuf import descriptor_pb2
from google.protobuf.descriptor import Descriptor
from google.protobuf.descriptor import FieldDescriptor as Field

ProtobufJsonSchema = dict[str, Any]


def _scalar(kind: int) -> ProtobufJsonSchema:
    if kind == Field.TYPE_BOOL:
        return {"type": "boolean"}
    if kind == Field.TYPE_BYTES:
        return {"type": "string", "contentEncoding": "base64"}
    if kind == Field.TYPE_STRING:
        return {"type": "string"}
    if kind in (Field.TYPE_FLOAT, Field.TYPE_DOUBLE):
        return {
            "anyOf": [
                {"type": "number"},
                {"type": "string", "enum": ["NaN", "Infinity", "-Infinity"]},
            ]
        }
    if kind in (Field.TYPE_UINT32, Field.TYPE_FIXED32):
        return {"type": "integer", "minimum": 0, "maximum": 4294967295}
    if kind in (Field.TYPE_UINT64, Field.TYPE_FIXED64):
        return {"type": "string", "pattern": "^[0-9]+$"}
    if kind in (Field.TYPE_INT64, Field.TYPE_SINT64, Field.TYPE_SFIXED64):
        return {"type": "string", "pattern": "^-?[0-9]+$"}
    return {"type": "integer"}


def _well_known(message: Descriptor) -> ProtobufJsonSchema | None:
    if message.file.package != "google.protobuf":
        return None
    match message.name:
        case "Any" | "Struct":
            return {"type": "object", "additionalProperties": True}
        case "Value":
            return {}
        case "ListValue":
            return {"type": "array", "items": {}}
        case "FieldMask":
            return {"type": "string"}
        case "Timestamp":
            return {"type": "string", "format": "date-time"}
        case "Duration":
            return {"type": "string", "pattern": r"^-?[0-9]+(?:\.[0-9]{1,9})?s$"}
        case _ if message.file.name == "google/protobuf/wrappers.proto":
            return _scalar(message.fields_by_name["value"].type)
    return None


def _oneofs(message: Descriptor) -> list[ProtobufJsonSchema]:
    if not message.oneofs:
        return []
    # Python descriptors also expose synthetic oneofs for proto3 optional fields.
    proto = descriptor_pb2.DescriptorProto()
    message.CopyToProto(proto)
    synthetic = {field.oneof_index for field in proto.field if field.proto3_optional}
    constraints = []
    for group in message.oneofs:
        if group.index in synthetic:
            continue
        choices = [{"required": [field.json_name]} for field in group.fields]
        constraints.append({"oneOf": [*choices, {"not": {"anyOf": choices}}]})
    return constraints


def protobuf_json_schema(message: Descriptor) -> ProtobufJsonSchema:
    """Project a message descriptor into JSON Schema without inferring business rules."""
    definitions: dict[str, ProtobufJsonSchema] = {}

    def field_schema(field: Field) -> ProtobufJsonSchema:
        child = field.message_type
        if child is not None:
            if child.GetOptions().map_entry:
                return {
                    "type": "object",
                    "additionalProperties": field_schema(child.fields_by_name["value"]),
                }
            schema = define(child)
        elif field.enum_type is not None:
            schema = {"type": "string", "enum": [item.name for item in field.enum_type.values]}
        else:
            schema = _scalar(field.type)
        return {"type": "array", "items": schema} if field.is_repeated else schema

    def define(current: Descriptor) -> ProtobufJsonSchema:
        name = current.full_name
        ref = {"$ref": f"#/$defs/{name}"}
        known = _well_known(current)
        if known is not None:
            definitions[name] = known
            return known
        if name in definitions:
            return ref
        # Publish the definition before traversing recursive fields.
        definition: ProtobufJsonSchema = {"type": "object", "additionalProperties": False}
        definitions[name] = definition
        definition["properties"] = {f.json_name: field_schema(f) for f in current.fields}
        required = [f.json_name for f in current.fields if f.is_required]
        if required:
            definition["required"] = required
        if groups := _oneofs(current):
            definition["allOf"] = groups
        return ref

    define(message)
    return {
        "$defs": definitions,
        "$ref": f"#/$defs/{message.full_name}",
        "$schema": "https://json-schema.org/draft/2020-12/schema",
    }
