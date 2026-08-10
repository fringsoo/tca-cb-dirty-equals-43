import ipaddress
import json
from typing import Any, Callable, TypeVar, overload
from uuid import UUID

from ._base import DirtyEquals
from ._utils import Omit, plain_repr

try:
    from typing import Literal
except ImportError:
    from typing_extensions import Literal  # type: ignore[misc]


class IsUUID(DirtyEquals[UUID]):
    """
    A class that checks if a value is a valid UUID, optionally checking UUID version.
    """

    def __init__(self, version: Literal[None, 1, 2, 3, 4, 5] = None):
        """
        Args:
            version: The version of the UUID to check, if omitted, all versions are accepted.

        ```py title="IsUUID"
        import uuid
        from dirty_equals import IsUUID

        assert 'edf9f29e-45c7-431c-99db-28ea44df9785' == IsUUID
        assert 'edf9f29e-45c7-431c-99db-28ea44df9785' == IsUUID(4)
        assert 'edf9f29e45c7431c99db28ea44df9785' == IsUUID(4)
        assert 'edf9f29e-45c7-431c-99db-28ea44df9785' != IsUUID(5)
        assert uuid.uuid4() == IsUUID(4)
        ```
        """
        self.version = version
        super().__init__(version or plain_repr('*'))

    def equals(self, other: Any) -> bool:
        if isinstance(other, UUID):
            uuid = other
        elif isinstance(other, str):
            uuid = UUID(other)
            if self.version is not None and uuid.version != self.version:
                return False
        else:
            return False

        if self.version:
            return uuid.version == self.version
        else:
            return True


class IsIP(DirtyEquals[Any]):
    """
    A class that checks if a value is a valid IP address or network, optionally checking the IP version and netmask.
    """

    def __init__(self, version: Literal[None, 4, 6] = None, *, netmask: Any = None):
        """
        Args:
            version: The IP version to check, if omitted, IPv4 and IPv6 values are accepted.
            netmask: The netmask to check. `version` must be specified when this is provided.

        Values are parsed using Python's standard [`ipaddress`][ipaddress] module and may be strings, bytes,
        integers, existing IP address objects, or existing IP network objects.

        ```py title="IsIP"
        import ipaddress
        from dirty_equals import IsIP

        assert '192.168.0.1' == IsIP
        assert '192.168.0.0/24' == IsIP(4)
        assert '2001:db8::1' == IsIP(6)
        assert b'\xC0\xA8\x00\x01' == IsIP(4)
        assert 3232235521 == IsIP(4)
        assert ipaddress.ip_address('2001:db8::1') == IsIP(6)

        assert '192.168.0.0/24' == IsIP(4, netmask=24)
        assert '192.168.0.0/24' == IsIP(4, netmask='255.255.255.0')
        assert '2001:db8::/64' == IsIP(6, netmask='ffff:ffff:ffff:ffff::')

        assert '192.168.0.1' != IsIP(6)
        assert '192.168.0.0/24' != IsIP(4, netmask=16)
        ```
        """
        if version not in (None, 4, 6):
            raise ValueError('IP version must be 4 or 6')
        if netmask is not None and version is None:
            raise TypeError('To check the netmask you must specify the IP version')

        self.version = version
        self.netmask = netmask
        if netmask is None:
            self.expected_netmask = None
        else:
            assert version is not None
            self.expected_netmask = self._prepare_netmask(version, netmask)

        super().__init__(Omit if version is None else version, netmask=Omit if netmask is None else netmask)

    @staticmethod
    def _prepare_netmask(version: Literal[4, 6], netmask: Any) -> Any:
        base_address = '0.0.0.0' if version == 4 else '::'
        try:
            return ipaddress.ip_network(f'{base_address}/{netmask}', strict=False).netmask
        except ValueError:
            address = ipaddress.ip_address(netmask)
            if address.version != version:
                raise ValueError(f'netmask does not match IPv{version}')

            bits = bin(int(address))[2:].zfill(address.max_prefixlen)
            if '01' in bits:
                raise ValueError(f'{netmask!r} is not a valid IPv{version} netmask')
            return address

    def equals(self, other: Any) -> bool:
        network = ipaddress.ip_network(other, strict=False)

        if self.version is not None and network.version != self.version:
            return False
        if self.expected_netmask is not None and network.netmask != self.expected_netmask:
            return False
        return True


AnyJson = object
JsonType = TypeVar('JsonType', AnyJson, Any)


class IsJson(DirtyEquals[JsonType]):
    """
    A class that checks if a value is a JSON object, and check the contents of the JSON.
    """

    @overload
    def __init__(self, expected_value: JsonType = AnyJson):
        ...

    @overload
    def __init__(self, **expected_kwargs: Any):
        ...

    def __init__(self, expected_value: JsonType = AnyJson, **expected_kwargs: Any):
        """
        Args:
            expected_value: Value to compare the JSON to, if omitted, any JSON is accepted.
            **expected_kwargs: Keyword arguments forming a dict to compare the JSON to,
                `expected_value` and `expected_kwargs` may not be combined.

        As with any `dirty_equals` type, types can be nested to provide more complex checks.

        !!! note
            Like [`IsInstance`][dirty_equals.IsInstance], `IsJson` can be parameterized or initialised with a value -
            `IsJson[xyz]` is exactly equivalent to `IsJson(xyz)`.

            This allows usage to be analogous to type hints.


        ```py title="IsJson"
        from dirty_equals import IsJson, IsStrictDict, IsPositiveInt

        assert '{"a": 1, "b": 2}' == IsJson
        assert '{"a": 1, "b": 2}' == IsJson(a=1, b=2)
        assert '{"a": 1}' != IsJson(a=2)
        assert 'invalid json' != IsJson
        assert '{"a": 1}' == IsJson(a=IsPositiveInt)
        assert '"just a quoted string"' == IsJson('just a quoted string')

        assert '{"a": 1, "b": 2}' == IsJson[IsStrictDict(a=1, b=2)]
        assert '{"b": 2, "a": 1}' != IsJson[IsStrictDict(a=1, b=2)]
        ```
        """
        if expected_kwargs:
            if expected_value is not AnyJson:
                raise TypeError('IsJson requires either an argument or kwargs, not both')
            self.expected_value: Any = expected_kwargs
        else:
            self.expected_value = expected_value
        super().__init__(plain_repr('*') if expected_value is AnyJson else expected_value)

    def __class_getitem__(cls, expected_type: JsonType) -> 'IsJson[JsonType]':
        return cls(expected_type)

    def equals(self, other: Any) -> bool:
        if isinstance(other, (str, bytes)):
            v = json.loads(other)
            if self.expected_value is AnyJson:
                return True
            else:
                return v == self.expected_value
        else:
            return False


class FunctionCheck(DirtyEquals[Any]):
    """
    Use a function to check if a value "equals" whatever you want to check
    """

    def __init__(self, func: Callable[[Any], bool]):
        """
        Args:
            func: callable that takes a value and returns a bool.

        ```py title="FunctionCheck"
        from dirty_equals import FunctionCheck

        def is_even(x):
            return x % 2 == 0

        assert 2 == FunctionCheck(is_even)
        assert 3 != FunctionCheck(is_even)
        ```
        """
        self.func = func
        super().__init__(plain_repr(func.__name__))

    def equals(self, other: Any) -> bool:
        return self.func(other)
