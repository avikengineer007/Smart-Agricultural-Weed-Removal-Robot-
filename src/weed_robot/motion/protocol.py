"""Versioned serial protocol with CRC16 and acknowledgements."""

from dataclasses import dataclass


PROTOCOL_VERSION = 1


def crc16_ccitt(data: bytes) -> int:
    """Compute CRC-16-CCITT (0x1021) over bytes."""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def encode_command(seq: int, cmd: str, args: str = "", version: int = PROTOCOL_VERSION) -> str:
    """Encode a versioned command frame: V<ver>|<seq>|<cmd>|<args>|<crc16>."""
    payload = f"V{version}|{seq}|{cmd}|{args}"
    crc = crc16_ccitt(payload.encode("ascii"))
    return f"{payload}|{crc:04X}"


@dataclass(frozen=True)
class AckResponse:
    version: int
    seq: int
    status: str  # "ACK" or "ERR"
    detail: str


def parse_response(line: str) -> AckResponse:
    """Parse an ACK/ERR response frame from the ESP32."""
    parts = line.strip().split("|")
    if len(parts) < 4 or not parts[0].startswith("V"):
        raise ValueError(f"Malformed response frame: {line!r}")
    version = int(parts[0][1:])
    if version != PROTOCOL_VERSION:
        raise ValueError(f"Unsupported protocol version: {version}")
    seq = int(parts[1])
    status = parts[2]
    detail = parts[3]
    return AckResponse(version=version, seq=seq, status=status, detail=detail)
