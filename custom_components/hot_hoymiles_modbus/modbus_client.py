from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from pymodbus.client import ModbusSerialClient, ModbusTcpClient

@dataclass(frozen=True)
class ModbusReader:
    client: ModbusTcpClient | ModbusSerialClient
    unit_id: int
    timeout: int
    address_offset: int

    @classmethod
    def tcp(cls, host: str, port: int, unit_id: int, timeout: int, address_offset: int) -> "ModbusReader":
        client = ModbusTcpClient(host=host, port=port, timeout=timeout)
        return cls(client=client, unit_id=unit_id, timeout=timeout, address_offset=address_offset)

    @classmethod
    def serial(
        cls,
        port: str,
        baudrate: int,
        parity: str,
        stopbits: int,
        bytesize: int,
        unit_id: int,
        timeout: int,
        address_offset: int,
    ) -> "ModbusReader":
        client = ModbusSerialClient(
            port=port,
            baudrate=baudrate,
            parity=parity,
            stopbits=stopbits,
            bytesize=bytesize,
            timeout=timeout,
        )
        return cls(client=client, unit_id=unit_id, timeout=timeout, address_offset=address_offset)

    def read_input_registers(self, ranges: Iterable[tuple[int, int]]) -> dict[int, int]:
        if not self.client.connect():
            raise ConnectionError("Failed to connect to Modbus device")

        try:
            data: dict[int, int] = {}
            for start, count in ranges:
                result = self.client.read_input_registers(
                    start + self.address_offset,
                    count,
                    unit=self.unit_id,
                )
                if result.isError():
                    raise RuntimeError(f"Modbus error reading {start}:{count}: {result}")
                for i, value in enumerate(result.registers):
                    data[start + i] = value
            return data
        finally:
            self.client.close()
