from google.api import annotations_pb2 as _annotations_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class ApiResourceOperation(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    API_RESOURCE_OPERATION_UNSPECIFIED: _ClassVar[ApiResourceOperation]
    API_RESOURCE_OPERATION_LIST: _ClassVar[ApiResourceOperation]
    API_RESOURCE_OPERATION_GET: _ClassVar[ApiResourceOperation]
    API_RESOURCE_OPERATION_CREATE: _ClassVar[ApiResourceOperation]
    API_RESOURCE_OPERATION_DELETE: _ClassVar[ApiResourceOperation]
API_RESOURCE_OPERATION_UNSPECIFIED: ApiResourceOperation
API_RESOURCE_OPERATION_LIST: ApiResourceOperation
API_RESOURCE_OPERATION_GET: ApiResourceOperation
API_RESOURCE_OPERATION_CREATE: ApiResourceOperation
API_RESOURCE_OPERATION_DELETE: ApiResourceOperation

class ApiNamespace(_message.Message):
    __slots__ = ("name",)
    NAME_FIELD_NUMBER: _ClassVar[int]
    name: str
    def __init__(self, name: _Optional[str] = ...) -> None: ...

class ListApiNamespacesRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class ListApiNamespacesResponse(_message.Message):
    __slots__ = ("namespaces",)
    NAMESPACES_FIELD_NUMBER: _ClassVar[int]
    namespaces: _containers.RepeatedCompositeFieldContainer[ApiNamespace]
    def __init__(self, namespaces: _Optional[_Iterable[_Union[ApiNamespace, _Mapping]]] = ...) -> None: ...

class ApiGroup(_message.Message):
    __slots__ = ("name", "versions")
    NAME_FIELD_NUMBER: _ClassVar[int]
    VERSIONS_FIELD_NUMBER: _ClassVar[int]
    name: str
    versions: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, name: _Optional[str] = ..., versions: _Optional[_Iterable[str]] = ...) -> None: ...

class GetApiNamespaceRequest(_message.Message):
    __slots__ = ("namespace",)
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    def __init__(self, namespace: _Optional[str] = ...) -> None: ...

class GetApiNamespaceResponse(_message.Message):
    __slots__ = ("namespace", "groups")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    GROUPS_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    groups: _containers.RepeatedCompositeFieldContainer[ApiGroup]
    def __init__(self, namespace: _Optional[str] = ..., groups: _Optional[_Iterable[_Union[ApiGroup, _Mapping]]] = ...) -> None: ...

class ApiResource(_message.Message):
    __slots__ = ("name", "kind", "operations")
    NAME_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    OPERATIONS_FIELD_NUMBER: _ClassVar[int]
    name: str
    kind: str
    operations: _containers.RepeatedScalarFieldContainer[ApiResourceOperation]
    def __init__(self, name: _Optional[str] = ..., kind: _Optional[str] = ..., operations: _Optional[_Iterable[_Union[ApiResourceOperation, str]]] = ...) -> None: ...

class GetApiGroupVersionRequest(_message.Message):
    __slots__ = ("namespace", "group", "version")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    GROUP_FIELD_NUMBER: _ClassVar[int]
    VERSION_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    group: str
    version: str
    def __init__(self, namespace: _Optional[str] = ..., group: _Optional[str] = ..., version: _Optional[str] = ...) -> None: ...

class GetApiGroupVersionResponse(_message.Message):
    __slots__ = ("namespace", "group", "version", "resources")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    GROUP_FIELD_NUMBER: _ClassVar[int]
    VERSION_FIELD_NUMBER: _ClassVar[int]
    RESOURCES_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    group: str
    version: str
    resources: _containers.RepeatedCompositeFieldContainer[ApiResource]
    def __init__(self, namespace: _Optional[str] = ..., group: _Optional[str] = ..., version: _Optional[str] = ..., resources: _Optional[_Iterable[_Union[ApiResource, _Mapping]]] = ...) -> None: ...
