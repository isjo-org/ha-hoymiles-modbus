from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.core import callback

from .const import (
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
    CONNECTION_TCP,
    DEFAULT_ADDRESS_OFFSET,
    DEFAULT_BAUDRATE,
    DEFAULT_BYTE_ORDER,
    DEFAULT_CONNECTION_TYPE,
    DEFAULT_MODEL,
    DEFAULT_NAME,
    DEFAULT_PORT,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_TIMEOUT,
    DEFAULT_UNIT_ID,
    DEFAULT_WORD_ORDER,
    DOMAIN,
    MODEL_AUTO,
    MODEL_G1G2,
    MODEL_G3,
    WORD_ORDER_BIG,
    WORD_ORDER_LITTLE,
    BYTE_ORDER_BIG,
    BYTE_ORDER_LITTLE,
)


class HotHoymilesConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: config_entries.ConfigEntry):
        return HotHoymilesOptionsFlowHandler(config_entry)

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            conn_type = user_input[CONF_CONNECTION_TYPE]
            if conn_type == CONNECTION_SERIAL:
                return await self.async_step_serial()
            return await self.async_step_tcp()

        schema = vol.Schema(
            {
                vol.Required(CONF_CONNECTION_TYPE, default=DEFAULT_CONNECTION_TYPE): vol.In(
                    [CONNECTION_TCP, CONNECTION_SERIAL]
                )
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)

    async def async_step_tcp(self, user_input=None):
        if user_input is not None:
            title = user_input.pop(CONF_NAME)
            return self.async_create_entry(title=title, data={**user_input, CONF_CONNECTION_TYPE: CONNECTION_TCP})

        schema = vol.Schema(
            {
                vol.Required(CONF_NAME, default=DEFAULT_NAME): str,
                vol.Required(CONF_HOST): str,
                vol.Optional(CONF_PORT, default=DEFAULT_PORT): int,
                vol.Optional(CONF_UNIT_ID, default=DEFAULT_UNIT_ID): int,
                vol.Optional(CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL): int,
                vol.Optional(CONF_TIMEOUT, default=DEFAULT_TIMEOUT): int,
                vol.Optional(CONF_ADDRESS_OFFSET, default=DEFAULT_ADDRESS_OFFSET): vol.In([0, 1]),
                vol.Optional(CONF_MODEL, default=DEFAULT_MODEL): vol.In([MODEL_AUTO, MODEL_G1G2, MODEL_G3]),
                vol.Optional(CONF_WORD_ORDER, default=DEFAULT_WORD_ORDER): vol.In([WORD_ORDER_BIG, WORD_ORDER_LITTLE]),
                vol.Optional(CONF_BYTE_ORDER, default=DEFAULT_BYTE_ORDER): vol.In([BYTE_ORDER_BIG, BYTE_ORDER_LITTLE]),
            }
        )
        return self.async_show_form(step_id="tcp", data_schema=schema)

    async def async_step_serial(self, user_input=None):
        if user_input is not None:
            title = user_input.pop(CONF_NAME)
            return self.async_create_entry(title=title, data={**user_input, CONF_CONNECTION_TYPE: CONNECTION_SERIAL})

        schema = vol.Schema(
            {
                vol.Required(CONF_NAME, default=DEFAULT_NAME): str,
                vol.Required(CONF_SERIAL_PORT): str,
                vol.Optional(CONF_BAUDRATE, default=DEFAULT_BAUDRATE): int,
                vol.Optional(CONF_PARITY, default="N"): vol.In(["N", "E", "O"]),
                vol.Optional(CONF_STOPBITS, default=1): vol.In([1, 2]),
                vol.Optional(CONF_BYTESIZE, default=8): vol.In([7, 8]),
                vol.Optional(CONF_UNIT_ID, default=DEFAULT_UNIT_ID): int,
                vol.Optional(CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL): int,
                vol.Optional(CONF_TIMEOUT, default=DEFAULT_TIMEOUT): int,
                vol.Optional(CONF_ADDRESS_OFFSET, default=DEFAULT_ADDRESS_OFFSET): vol.In([0, 1]),
                vol.Optional(CONF_MODEL, default=DEFAULT_MODEL): vol.In([MODEL_AUTO, MODEL_G1G2, MODEL_G3]),
                vol.Optional(CONF_WORD_ORDER, default=DEFAULT_WORD_ORDER): vol.In([WORD_ORDER_BIG, WORD_ORDER_LITTLE]),
                vol.Optional(CONF_BYTE_ORDER, default=DEFAULT_BYTE_ORDER): vol.In([BYTE_ORDER_BIG, BYTE_ORDER_LITTLE]),
            }
        )
        return self.async_show_form(step_id="serial", data_schema=schema)


class HotHoymilesOptionsFlowHandler(config_entries.OptionsFlow):
    def __init__(self, entry: config_entries.ConfigEntry) -> None:
        self.entry = entry

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        schema = vol.Schema(
            {
                vol.Optional(
                    CONF_UNIT_ID,
                    default=self.entry.options.get(CONF_UNIT_ID, self.entry.data.get(CONF_UNIT_ID, DEFAULT_UNIT_ID)),
                ): int,
                vol.Optional(
                    CONF_SCAN_INTERVAL,
                    default=self.entry.options.get(
                        CONF_SCAN_INTERVAL, self.entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
                    ),
                ): int,
                vol.Optional(
                    CONF_TIMEOUT,
                    default=self.entry.options.get(CONF_TIMEOUT, self.entry.data.get(CONF_TIMEOUT, DEFAULT_TIMEOUT)),
                ): int,
                vol.Optional(
                    CONF_ADDRESS_OFFSET,
                    default=self.entry.options.get(
                        CONF_ADDRESS_OFFSET, self.entry.data.get(CONF_ADDRESS_OFFSET, DEFAULT_ADDRESS_OFFSET)
                    ),
                ): vol.In([0, 1]),
                vol.Optional(
                    CONF_MODEL,
                    default=self.entry.options.get(CONF_MODEL, self.entry.data.get(CONF_MODEL, DEFAULT_MODEL)),
                ): vol.In([MODEL_AUTO, MODEL_G1G2, MODEL_G3]),
                vol.Optional(
                    CONF_WORD_ORDER,
                    default=self.entry.options.get(CONF_WORD_ORDER, self.entry.data.get(CONF_WORD_ORDER, DEFAULT_WORD_ORDER)),
                ): vol.In([WORD_ORDER_BIG, WORD_ORDER_LITTLE]),
                vol.Optional(
                    CONF_BYTE_ORDER,
                    default=self.entry.options.get(CONF_BYTE_ORDER, self.entry.data.get(CONF_BYTE_ORDER, DEFAULT_BYTE_ORDER)),
                ): vol.In([BYTE_ORDER_BIG, BYTE_ORDER_LITTLE]),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
