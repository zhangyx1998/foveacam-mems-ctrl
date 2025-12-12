# ==============================================================================
# Author: Yuxuan Zhang (dev@z-yx.cc)
# License: TBD (UNLICENSED)
# ==============================================================================

from contextlib import contextmanager
from serial import Serial
from serial.tools import list_ports

from lib.cobs import COBS
from lib.fcmp import FCMP
from lib.stdint import uint16
from lib.util import bytes_repr, clamp, loop_for


def locate(vid, pid):
    ports = list_ports.comports()
    for port in ports:
        if port.vid == vid and port.pid == pid:
            return port.device
    return None


class Driver(Serial):
    def __init__(
        self,
        vid: int = 0x16C0,
        pid: int = 0x0483,
        baudrate: int = 115200,
        verbose: bool = False,
    ):
        self.verbose = verbose
        port = locate(vid, pid)
        if port is None:
            self.is_open = False
            raise IOError(f"Serial device {vid:04X}:{pid:04X} not found.")
        super().__init__(port, baudrate=baudrate, timeout=0.001)
        if not self.is_open:
            raise IOError(f"Failed to open serial port {self.portstr}")
        self.write(bytes([0] * 8))

    def config(self, *, enable: bool = False):
        """Configure the MEMS device."""
        if not self.is_open:
            raise IOError("Serial port is not open.")
        config = 1 if enable else 0
        if self.verbose:
            config |= 1 << 0xF
        self(
            FCMP.Method.SET,
            FCMP.Field.CFG,
            uint16(config),
            expect=(FCMP.Method.ACK, FCMP.Field.CFG),
        )
        return self

    def lpf(self, lpf: int = 120):
        """Configure the MEMS device."""
        if not self.is_open:
            raise IOError("Serial port is not open.")
        self(
            FCMP.Method.SET,
            FCMP.Field.LPF,
            uint16(lpf),
            expect=(FCMP.Method.ACK, FCMP.Field.LPF),
        )
        return self

    def bias(self, bias: float = 100.0):
        """Configure the MEMS device."""
        if not self.is_open:
            raise IOError("Serial port is not open.")
        bias = clamp(bias, 0.0, 200.0) / 200.0
        value = int(round(bias * 0xFFFF))
        self(
            FCMP.Method.SET,
            FCMP.Field.BIA,
            uint16(value),
            expect=(FCMP.Method.ACK, FCMP.Field.BIA),
        )
        return self

    def program(self, actions: list[bytes | None], *, swap: bool = False):
        """Program the MEMS device with a list of actions."""
        if not self.is_open:
            raise IOError("Serial port is not open.")
        actions = [a for a in actions if a is not None]
        # Each action takes 4 bytes.
        # Protocol header/checksum takes 2 bytes.
        # Preamble (offset) takes 2 bytes.
        # COBS frame limit is 254 bytes.
        # Hence: 254 - 2 - 2 = 250 bytes for actions.
        # That is 62 actions per frame.
        for offset in range(0, len(actions), 62):
            frame = actions[offset : offset + 62]
            self(
                FCMP.Method.SET,
                FCMP.Field.PRG,
                uint16(offset),
                *frame,
                expect=(FCMP.Method.ACK, FCMP.Field.PRG),
            )
        if swap:
            self(
                FCMP.Method.SET,
                FCMP.Field.SWP,
                expect=(FCMP.Method.ACK, FCMP.Field.SWP),
            )

    @contextmanager
    def enable(self):
        if not self.is_open:
            raise IOError("Serial port is not open.")
        try:
            self.config(enable=True)
            yield self
        finally:
            self.config(enable=False)

    def __call__(
        self,
        method: FCMP.Method,
        field: FCMP.Field,
        *args: bytes,
        expect: tuple[FCMP.Method, FCMP.Field] | None = None,
        retry_interval: float = 0.2,
    ) -> bytes:
        while True:
            print("[DRV]", "<<", method.name, field.name, bytes_repr(b"".join(args)))
            packet = FCMP.encode(method, field, *args)
            print("[DRV]", "WRITE", bytes_repr(packet))
            self.write(COBS.encode(packet))
            self.flush()
            if expect is None:
                return b""
            m, f = expect
            for _ in loop_for(retry_interval):
                ack = self.expect(m, f)
                if ack is not None:
                    return ack

    rx: bytes = b""

    def recv(self):
        self.rx += self.read(size=128)
        frame, self.rx = COBS.decode(self.rx)
        if frame is None:
            return None
        try:
            packet = FCMP.decode(frame)
            if packet is None:
                print(f"Invalid frame: {frame.hex()}")
                return None
        except ValueError as e:
            print(f"Decoding error: {e} for frame {bytes_repr(frame)}")
            return None
        method, field, payload = packet
        if method == FCMP.Method.LOG:
            try:
                print(f"[LOG] >> {payload.decode('ascii')}")
            except UnicodeDecodeError:
                print(f"[LOG] >> {bytes_repr(payload)}")
            return None
        else:
            print(f"[{method.name}::{field.name}] {bytes_repr(payload)}")
            if method == FCMP.Method.REJ:
                print(f"[{method.name}::{field.name}] {payload.decode('ascii')}")
            return method, field, payload

    def expect(self, method: FCMP.Method, field: FCMP.Field) -> bytes:
        result = self.recv()
        if result is None:
            return
        m, f, payload = result
        if m == method and f == field:
            return payload or b""
