from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    BYTE_ORDER_LITTLE,
    CONF_ADDRESS_OFFSET,
    CONF_BAUDRATE,
    CONF_BYTE_ORDER,
    CONF_BYTESIZE,
    CONF_CONNECTION_TYPE,
    CONF_HOST,
    CONF_MODEL,
    CONF_PARITY,
    CONF_PORT,
    CONF_SCAN_INTERVAL,
    CONF_SERIAL_PORT,
    CONF_STOPBITS,
    CONF_TIMEOUT,
    CONF_UNIT_ID,
    CONF_WORD_ORDER,
    CONNECTION_SERIAL,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_TIMEOUT,
    DEFAULT_UNIT_ID,
    MODEL_AUTO,
    MODEL_G1G2,
    MODEL_G3,
    READ_CHUNK_SIZE,
)
from .modbus_client import ModbusReader
from .registers import INPUT_REGISTERS

_LOGGER = logging.getLogger(__name__)


class HotHoymilesCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.entry = entry
        self._model = entry.options.get(CONF_MODEL, entry.data.get(CONF_MODEL, MODEL_AUTO))
        self._address_offset = entry.options.get(CONF_ADDRESS_OFFSET, entry.data.get(CONF_ADDRESS_OFFSET, 0))
        self._word_order = entry.options.get(CONF_WORD_ORDER, entry.data.get(CONF_WORD_ORDER, "big"))
        self._byte_order = entry.options.get(CONF_BYTE_ORDER, entry.data.get(CONF_BYTE_ORDER, "big"))

        update_interval = timedelta(
            seconds=entry.options.get(CONF_SCAN_INTERVAL, entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL))
        )

        super().__init__(
            hass,
            logger=_LOGGER,
            name=entry.title,
            update_interval=update_interval,
        )

        self._registers = self._filter_registers(INPUT_REGISTERS)
        self._ranges = _build_read_ranges(self._registers)
        self._reader = self._build_reader(entry)

    def _filter_registers(self, regs: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if self._model == MODEL_AUTO:
            return regs
        if self._model == MODEL_G1G2:
            return [r for r in regs if r.get("model") in (None, MODEL_G1G2)]
        if self._model == MODEL_G3:
            return [r for r in regs if r.get("model") in (None, MODEL_G3)]
        return regs

    def _build_reader(self, entry: ConfigEntry) -> ModbusReader:
        conn_type = entry.data.get(CONF_CONNECTION_TYPE)
        timeout = entry.options.get(CONF_TIMEOUT, entry.data.get(CONF_TIMEOUT, DEFAULT_TIMEOUT))
        unit_id = entry.options.get(CONF_UNIT_ID, entry.data.get(CONF_UNIT_ID, DEFAULT_UNIT_ID))

        if conn_type == CONNECTION_SERIAL:
            return ModbusReader.serial(
                port=entry.data[CONF_SERIAL_PORT],
                baudrate=entry.data[CONF_BAUDRATE],
                parity=entry.data[CONF_PARITY],
                stopbits=entry.data[CONF_STOPBITS],
                bytesize=entry.data[CONF_BYTESIZE],
                unit_id=unit_id,
                timeout=timeout,
                address_offset=self._address_offset,
            )

        return ModbusReader.tcp(
            host=entry.data[CONF_HOST],
            port=entry.data[CONF_PORT],
            unit_id=unit_id,
            timeout=timeout,
            address_offset=self._address_offset,
        )


    @property
    def registers(self) -> list[dict[str, Any]]:
        return self._registers

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            raw = await self.hass.async_add_executor_job(self._reader.read_input_registers, self._ranges)
        except Exception as exc:
            raise UpdateFailed(str(exc)) from exc

        data: dict[str, Any] = {}
        for reg in self._registers:
            value = _decode_register(raw, reg, self._word_order, self._byte_order)
            if value is not None:
                data[reg["key"]] = value
        return data


def _build_read_ranges(registers: list[dict[str, Any]]) -> list[tuple[int, int]]:
    if not registers:
        return []
    min_addr = min(r["address"] for r in registers)
    max_addr = max(r["address"] + _register_size(r) - 1 for r in registers)
    ranges: list[tuple[int, int]] = []
    addr = min_addr
    while addr <= max_addr:
        count = min(READ_CHUNK_SIZE, max_addr - addr + 1)
        ranges.append((addr, count))
        addr += count
    return ranges


def _register_size(reg: dict[str, Any]) -> int:
    dtype = reg.get("type")
    if dtype in ("I32", "U32", "H32"):
        return 2
    if dtype == "U64":
        return 4
    return 1


def _apply_byte_order(word: int, byte_order: str) -> int:
    if byte_order == BYTE_ORDER_LITTLE:
        return ((word & 0xFF) << 8) | ((word >> 8) & 0xFF)
    return word


def _decode_register(raw: dict[int, int], reg: dict[str, Any], word_order: str, byte_order: str) -> Any:
    addr = reg["address"]
    dtype = reg.get("type")
    size = _register_size(reg)

    words = [raw.get(addr + i) for i in range(size)]
    if any(w is None for w in words):
        return None
    words = [_apply_byte_order(w, byte_order) for w in words]  # type: ignore[arg-type]

    if word_order == "little" and len(words) > 1:
        words = list(reversed(words))

    value: Any
    if dtype == "U16":
        value = words[0]
    elif dtype == "I16":
        value = words[0] - 0x10000 if words[0] & 0x8000 else words[0]
    elif dtype in ("U32", "H32"):
        value = (words[0] << 16) | words[1]
    elif dtype == "I32":
        value = (words[0] << 16) | words[1]
        if value & 0x80000000:
            value -= 0x100000000
    elif dtype == "U64":
        value = 0
        for w in words:
            value = (value << 16) | w
    else:
        value = words[0]

    if dtype == "H32":
        return f"0x{value:08X}"
    if dtype == "U64":
        return f"0x{value:016X}"

    scale = reg.get("scale") or 1
    if isinstance(value, int) and scale not in (0, 1):
        return value / scale
    return value
