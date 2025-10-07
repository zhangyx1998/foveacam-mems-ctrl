# ==============================================================================
# Author: Yuxuan Zhang (dev@z-yx.cc)
# License: TBD (UNLICENSED)
# ==============================================================================

from enum import Enum


class FCMP:
    """
    FoveaCam MEMS Control Protocol
    """
    METHOD_MASK = 0xF0

    class Method(Enum):
        # Frame is meaningless, will be discarded
        NOP = 0x00
        # Host side commands
        SET = 0x10
        GET = 0x20  # GET anticipates an ACK with response payload.
        # Device side responses
        ACK = 0x30
        REJ = 0x40
        # Synchronization method
        SYN = 0x80
        # Log messages for debugging purposes
        # The body of the frame will be a variable length string
        LOG = 0xF0

    FIELD_MASK = 0x0F

    class Field(Enum):
        # Variable length payload, or empty.
        ANY = 0x00
        # Configuration bits
        CFG = 0x01
        # Voltage bias of MEMS driver
        BIA = 0x02
        # MEMS low pass filter clock frequency
        LPF = 0x03
        # Write programmable actions
        PRG = 0x04
        # Swap action buffer to make prg into effect
        SWP = 0x05
        # System reset
        # NOT IMPLEMENTED
        SYS_RST = 0x0F

    @staticmethod
    def encode(method: Method, field: Field, *data: bytes) -> bytes:
        payload = bytearray([0, method.value | field.value, *b"".join(data)])
        # XOR all bytes in the payload with the first byte
        for byte in payload[1:]:
            payload[0] ^= byte
        return bytes(payload)

    @staticmethod
    def decode(frame: bytes) -> tuple[Method, Field, bytes] | None:
        if len(frame) < 2:
            return None

        checksum = frame[0]
        method = FCMP.Method(frame[1] & FCMP.METHOD_MASK)
        field = FCMP.Field(frame[1] & FCMP.FIELD_MASK)
        payload = frame[2:]

        # Verify checksum
        for byte in frame[1:]:
            checksum ^= byte

        if checksum != 0:
            return None

        return method, field, bytes(payload)
