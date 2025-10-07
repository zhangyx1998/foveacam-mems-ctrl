# ==============================================================================
# Author: Yuxuan Zhang (dev@z-yx.cc)
# License: TBD (UNLICENSED)
# ==============================================================================

from struct import pack


class uint8(bytes):
    def __new__(cls, value: int):
        return pack("<B", int(value) & 0xFF)


class uint16(bytes):
    def __new__(cls, value: int):
        return pack("<H", int(value) & 0xFFFF)


class uint32(bytes):
    def __new__(cls, value: int):
        return pack("<I", int(value) & 0xFFFFFFFF)


class int8(bytes):
    def __new__(cls, value: int):
        return pack("<b", int(value) & 0xFF)


class int16(bytes):
    def __new__(cls, value: int):
        return pack("<h", int(value) & 0xFFFF)


class int32(bytes):
    def __new__(cls, value: int):
        return pack("<i", int(value) & 0xFFFFFFFF)


class float8(bytes):
    def __new__(cls, value: float):
        if not (-128.0 <= value <= 127.0):
            raise ValueError("Value out of range for float8")
        return pack("<b", value)


class float16(bytes):
    def __new__(cls, value: float):
        if not (-32768.0 <= value <= 32767.0):
            raise ValueError("Value out of range for float16")
        return pack("<h", value)


class float32(bytes):
    def __new__(cls, value: float):
        if not (-3.4028235e38 <= value <= 3.4028235e38):
            raise ValueError("Value out of range for float32")
        return pack("<f", value)
