import ipaddress
import uuid

import pytest

from dirty_equals import FunctionCheck, IsIP, IsJson, IsUUID


@pytest.mark.parametrize(
    'other,dirty',
    [
        (uuid.uuid4(), IsUUID()),
        (uuid.uuid4(), IsUUID),
        (uuid.uuid4(), IsUUID(4)),
        ('edf9f29e-45c7-431c-99db-28ea44df9785', IsUUID),
        ('edf9f29e-45c7-431c-99db-28ea44df9785', IsUUID(4)),
        ('edf9f29e45c7431c99db28ea44df9785', IsUUID(4)),
        (uuid.uuid3(uuid.UUID('edf9f29e-45c7-431c-99db-28ea44df9785'), 'abc'), IsUUID),
        (uuid.uuid3(uuid.UUID('edf9f29e-45c7-431c-99db-28ea44df9785'), 'abc'), IsUUID(3)),
        (uuid.uuid1(), IsUUID(1)),
        (str(uuid.uuid1()), IsUUID(1)),
        ('ea9e828d-fd18-3898-99f3-5a46dbcee036', IsUUID(3)),
    ],
)
def test_is_uuid_true(other, dirty):
    assert other == dirty


@pytest.mark.parametrize(
    'other,dirty',
    [
        ('foobar', IsUUID()),
        ([1, 2, 3], IsUUID()),
        ('edf9f29e-45c7-431c-99db-28ea44df9785', IsUUID(5)),
        (uuid.uuid3(uuid.UUID('edf9f29e-45c7-431c-99db-28ea44df9785'), 'abc'), IsUUID(4)),
        (uuid.uuid1(), IsUUID(4)),
        ('edf9f29e-45c7-431c-99db-28ea44df9785', IsUUID(1)),
        ('ea9e828d-fd18-3898-99f3-5a46dbcee036', IsUUID(4)),
    ],
)
def test_is_uuid_false(other, dirty):
    assert other != dirty


def test_is_uuid_false_repr():
    is_uuid = IsUUID()
    with pytest.raises(AssertionError):
        assert '123' == is_uuid
    assert str(is_uuid) == 'IsUUID(*)'


def test_is_uuid4_false_repr():
    is_uuid = IsUUID(4)
    with pytest.raises(AssertionError):
        assert '123' == is_uuid
    assert str(is_uuid) == 'IsUUID(4)'


@pytest.mark.parametrize(
    'other,dirty',
    [
        ('192.168.0.1', IsIP()),
        ('192.168.0.1', IsIP),
        ('192.168.0.0/24', IsIP()),
        ('2001:db8::1', IsIP()),
        ('2001:db8::/64', IsIP()),
        ('192.168.0.1', IsIP(4)),
        ('192.168.0.0/24', IsIP(4)),
        ('2001:db8::1', IsIP(6)),
        ('2001:db8::/64', IsIP(6)),
        (b'\xC0\xA8\x00\x01', IsIP(4)),
        (b'\x20\x01\x06\x58' + (b'\x00' * 12), IsIP(6)),
        (3232235521, IsIP(4)),
        (ipaddress.ip_address('192.168.0.1'), IsIP(4)),
        (ipaddress.ip_address('2001:db8::1'), IsIP(6)),
        (ipaddress.ip_network('192.168.0.0/24'), IsIP(4, netmask='255.255.255.0')),
        ('192.168.0.1/24', IsIP(4, netmask=24)),
        ('192.168.0.1/255.255.255.0', IsIP(4, netmask='255.255.255.0')),
        ('192.168.0.1/0.0.0.255', IsIP(4, netmask=24)),
        ('2001:db8::/64', IsIP(6, netmask=64)),
        ('2001:db8::/64', IsIP(6, netmask='ffff:ffff:ffff:ffff::')),
    ],
)
def test_is_ip_true(other, dirty):
    assert other == dirty


@pytest.mark.parametrize(
    'other,dirty',
    [
        ('not an ip address', IsIP()),
        ([1, 2, 3], IsIP()),
        (b'abc', IsIP()),
        (-1, IsIP()),
        ('192.168.0.1', IsIP(6)),
        ('2001:db8::1', IsIP(4)),
        ('192.168.0.1/24', IsIP(4, netmask=32)),
        ('2001:db8::/64', IsIP(6, netmask=128)),
    ],
)
def test_is_ip_false(other, dirty):
    assert other != dirty


@pytest.mark.parametrize(
    'dirty,expected_repr',
    [
        (IsIP(), 'IsIP()'),
        (IsIP(4), 'IsIP(4)'),
        (IsIP(4, netmask=24), 'IsIP(4, netmask=24)'),
        (IsIP(6, netmask='ffff:ffff:ffff:ffff::'), "IsIP(6, netmask='ffff:ffff:ffff:ffff::')"),
    ],
)
def test_is_ip_repr(dirty, expected_repr):
    assert repr(dirty) == expected_repr


def test_is_ip_false_repr():
    is_ip = IsIP()
    with pytest.raises(AssertionError):
        assert '123' == is_ip
    assert str(is_ip) == 'IsIP()'


def test_is_ip_netmask_requires_version():
    with pytest.raises(TypeError, match='To check the netmask you must specify the IP version'):
        IsIP(netmask=24)


def test_is_ip_invalid_version():
    with pytest.raises(ValueError, match='IP version must be 4 or 6'):
        IsIP(5)  # type: ignore[arg-type]


def test_is_ip_invalid_netmask():
    with pytest.raises(ValueError, match="'255.0.255.0' is not a valid IPv4 netmask"):
        IsIP(4, netmask='255.0.255.0')


@pytest.mark.parametrize('json_value', ['null', '"xyz"', '[1, 2, 3]', '{"a": 1}'])
def test_is_json_any_true(json_value):
    assert json_value == IsJson()
    assert json_value == IsJson


def test_is_json_any_false():
    is_json = IsJson()
    with pytest.raises(AssertionError):
        assert 'foobar' == is_json
    assert str(is_json) == 'IsJson(*)'


@pytest.mark.parametrize(
    'json_value,expected_value',
    [
        ('null', None),
        ('"xyz"', 'xyz'),
        ('[1, 2, 3]', [1, 2, 3]),
        ('{"a": 1}', {'a': 1}),
    ],
)
def test_is_json_specific_true(json_value, expected_value):
    assert json_value == IsJson(expected_value)
    assert json_value == IsJson[expected_value]


def test_is_json_invalid():
    assert 'invalid json' != IsJson
    assert 123 != IsJson
    assert [1, 2] != IsJson


def test_is_json_kwargs():
    assert '{"a": 1, "b": 2}' == IsJson(a=1, b=2)
    assert '{"a": 1, "b": 3}' != IsJson(a=1, b=2)


def test_is_json_specific_false():
    is_json = IsJson([1, 2, 3])
    with pytest.raises(AssertionError):
        assert '{"a": 1}' == is_json
    assert str(is_json) == 'IsJson([1, 2, 3])'


def test_equals_function():
    func_argument = None

    def foo(v):
        nonlocal func_argument
        func_argument = v
        return v % 2 == 0

    assert 4 == FunctionCheck(foo)
    assert func_argument == 4
    assert 5 != FunctionCheck(foo)


def test_equals_function_fail():
    def foobar(v):
        return False

    c = FunctionCheck(foobar)

    with pytest.raises(AssertionError):
        assert 4 == c

    assert str(c) == 'FunctionCheck(foobar)'


def test_json_both():
    with pytest.raises(TypeError, match='IsJson requires either an argument or kwargs, not both'):
        IsJson(1, a=2)
