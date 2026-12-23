"""Phase 3 tests: versioned serial protocol, CRC16, ACK/ERR parsing."""

import pytest

from weed_robot.motion.protocol import (
    crc16_ccitt,
    encode_command,
    parse_response,
)


def test_encode_command_and_crc() -> None:
    frame = encode_command(1, "HOME")
    parts = frame.split("|")
    assert parts[0] == "V1"
    assert parts[1] == "1"
    assert parts[2] == "HOME"
    assert len(parts[4]) == 4
    assert crc16_ccitt("V1|1|HOME|".encode("ascii")) == int(parts[4], 16)


def test_parse_ack_and_err() -> None:
    ack = parse_response("V1|7|ACK|XY")
    assert ack.seq == 7
    assert ack.status == "ACK"
    assert ack.detail == "XY"

    err = parse_response("V1|8|ERR|INTERLOCK")
    assert err.status == "ERR"
    assert err.detail == "INTERLOCK"


def test_parse_bad_version_raises() -> None:
    with pytest.raises(ValueError, match="Unsupported protocol version"):
        parse_response("V2|1|ACK|HOME")
