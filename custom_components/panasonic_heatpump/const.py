"""Panasonic CZ-TAW1 via GoHeishaMon."""
DOMAIN = "panasonic_heatpump"
EXT = "heishaopt"
BASE = "panasonic_heat_pump/sdc/"
MODES = ("Heat", "Cool", "Auto", "DHW", "Heat+DHW", "Cool+DHW", "Auto+DHW")
AUTO = {7: 2, 8: 6, 9: 2, 10: 6}
