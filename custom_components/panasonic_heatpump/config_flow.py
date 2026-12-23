import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_NAME

from homeassistant.core import callback
from .const import DOMAIN, EXT

class PanasonicHeatPumpConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Panasonic Heat Pump."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Handle the initial step."""
        errors = {}

        if user_input is not None:
            # Tworzymy wpis w HA
            return self.async_create_entry(
                title=user_input[CONF_NAME],
                data=user_input,
            )

        # Formularz
        data_schema = vol.Schema({
            vol.Required(CONF_NAME, default="Pompa Ciepła Panasonic"): str,
        })

        return self.async_show_form(
            step_id="user", data_schema=data_schema, errors=errors
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return Options()


class Options(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        options = self.config_entry.options
        errors = {}
        defaults = options
        if user_input is not None:
            model = (user_input.get("outdoor_model") or "").strip().upper()
            if len(model) <= 60:
                return self.async_create_entry(
                    title="", data={**options, **user_input, "outdoor_model": model}
                )
            errors["outdoor_model"] = "model_too_long"
            defaults = user_input

        # Keep transforms out of the schema rendered by the HA frontend.
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({
                vol.Required(EXT, default=defaults.get(EXT, False)): bool,
                vol.Optional("outdoor_model", default=defaults.get("outdoor_model", "")): str,
            }),
            errors=errors,
        )
