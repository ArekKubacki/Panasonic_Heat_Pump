from homeassistant.components.sensor import SensorDeviceClass, SensorStateClass
from .telemetry import Reading, numeric
from homeassistant.components.sensor import SensorEntity
from homeassistant.const import (
    UnitOfTemperature, UnitOfElectricCurrent,
    UnitOfFrequency, UnitOfPower, UnitOfTime, PERCENTAGE, REVOLUTIONS_PER_MINUTE
)

from .const import DOMAIN, EXT


SENSOR_DESCRIPTIONS = [
    ("current_dhw_temperature", "panasonic_heat_pump/sdc/DHW_Temp", UnitOfTemperature.CELSIUS, "mdi:thermometer"),
    ("current_pump_temperature", "panasonic_heat_pump/sdc/Z1_Temp", UnitOfTemperature.CELSIUS, "mdi:thermometer"),
    ("heat_energy_consumption", "panasonic_heat_pump/sdc/Heat_Energy_Consumption", UnitOfPower.WATT, "mdi:flash"),
    ("heat_energy_production", "panasonic_heat_pump/sdc/Heat_Energy_Production", UnitOfPower.WATT, "mdi:weather-sunny"),
    ("cool_energy_consumption", "panasonic_heat_pump/sdc/Cool_Energy_Consumption", UnitOfPower.WATT, "mdi:flash"),
    ("cool_energy_production", "panasonic_heat_pump/sdc/Cool_Energy_Production", UnitOfPower.WATT, "mdi:weather-snowy"),
    ("dhw_energy_consumption", "panasonic_heat_pump/sdc/DHW_Energy_Consumption", UnitOfPower.WATT, "mdi:flash"),
    ("dhw_energy_production", "panasonic_heat_pump/sdc/DHW_Energy_Production", UnitOfPower.WATT, "mdi:water"),
    ("main_inlet_temperature", "panasonic_heat_pump/sdc/Main_Inlet_Temp", UnitOfTemperature.CELSIUS, "mdi:thermometer"),
    ("main_outlet_temperature", "panasonic_heat_pump/sdc/Main_Outlet_Temp", UnitOfTemperature.CELSIUS, "mdi:thermometer"),
    ("compressor_frequency", "panasonic_heat_pump/sdc/Compressor_Freq", UnitOfFrequency.HERTZ, "mdi:fan"),
    ("compressor_current", "panasonic_heat_pump/sdc/Compressor_Current", UnitOfElectricCurrent.AMPERE, "mdi:gauge"),
    ("outside_temperature", "panasonic_heat_pump/sdc/Outside_Temp", UnitOfTemperature.CELSIUS, "mdi:thermometer"),
    ("operations_hours", "panasonic_heat_pump/sdc/Operations_Hours", UnitOfTime.HOURS, "mdi:clock-outline"),
    ("operations_counter", "panasonic_heat_pump/sdc/Operations_Counter", None, "mdi:counter"),
    ("fan1_motor_speed", "panasonic_heat_pump/sdc/Fan1_Motor_Speed", REVOLUTIONS_PER_MINUTE, "mdi:fan"),
    ("high_pressure", "panasonic_heat_pump/sdc/High_Pressure", "kgf/cm²", "mdi:gauge"),
    ("pump_speed", "panasonic_heat_pump/sdc/Pump_Speed", REVOLUTIONS_PER_MINUTE, "mdi:fan"),
    ("low_pressure", "panasonic_heat_pump/sdc/Low_Pressure", "kgf/cm²", "mdi:gauge"),
    ("pump_duty", "panasonic_heat_pump/sdc/Pump_Duty", PERCENTAGE, "mdi:fan-speed-1"),
    ("max_pump_duty", "panasonic_heat_pump/sdc/Max_Pump_Duty", "%", "mdi:fan-speed-3"),
]


# Additional readouts (topic, unit, enabled by default)
EXTRA = [
    ("Pump_Flow", 'L/min', True),
    ("Quiet_Mode_Schedule", None, False),
    ("Main_Target_Temp", '°C', True),
    ("Outside_Pipe_Temp", '°C', True),
    ("DHW_Heat_Delta", 'K', True),
    ("Heat_Delta", 'K', False),
    ("Cool_Delta", 'K', False),
    ("DHW_Holiday_Shift_Temp", 'K', False),
    ("Z1_Heat_Curve_Target_High_Temp", '°C', False),
    ("Z1_Heat_Curve_Target_Low_Temp", '°C', False),
    ("Z1_Heat_Curve_Outside_High_Temp", '°C', False),
    ("Z1_Heat_Curve_Outside_Low_Temp", '°C', False),
    ("Room_Thermostat_Temp", '°C', False),
    ("Z2_Heat_Request_Temp", '°C', False),
    ("Z2_Cool_Request_Temp", '°C', False),
    ("Z1_Water_Temp", '°C', False),
    ("Z2_Water_Temp", '°C', False),
    ("Z1_Water_Target_Temp", '°C', False),
    ("Z2_Water_Target_Temp", '°C', False),
    ("Error", None, True),
    ("Room_Holiday_Shift_Temp", 'K', False),
    ("Buffer_Temp", '°C', False),
    ("Solar_Temp", '°C', False),
    ("Pool_Temp", '°C', False),
    ("Main_Hex_Outlet_Temp", '°C', True),
    ("Discharge_Temp", '°C', True),
    ("Inside_Pipe_Temp", '°C', True),
    ("Defrost_Temp", '°C', False),
    ("Eva_Outlet_Temp", '°C', True),
    ("Bypass_Outlet_Temp", '°C', False),
    ("Ipm_Temp", '°C', True),
    ("Z2_Temp", '°C', False),
    ("DHW_Heater_State", None, False),
    ("Room_Heater_State", None, False),
    ("Fan2_Motor_Speed", 'rpm', False),
    ("Sterilization_Temp", '°C', False),
    ("Sterilization_Max_Time", 'min', False),
    ("Z1_Cool_Curve_Target_High_Temp", '°C', False),
    ("Z1_Cool_Curve_Target_Low_Temp", '°C', False),
    ("Z1_Cool_Curve_Outside_High_Temp", '°C', False),
    ("Z1_Cool_Curve_Outside_Low_Temp", '°C', False),
    ("Heating_Mode", None, True),
    ("Heater_On_Outdoor_Temp", '°C', False),
    ("Heat_To_Cool_Temp", '°C', False),
    ("Cool_To_Heat_Temp", '°C', False),
    ("Cooling_Mode", None, False),
    ("Z2_Heat_Curve_Target_High_Temp", '°C', False),
    ("Z2_Heat_Curve_Target_Low_Temp", '°C', False),
    ("Z2_Heat_Curve_Outside_High_Temp", '°C', False),
    ("Z2_Heat_Curve_Outside_Low_Temp", '°C', False),
    ("Z2_Cool_Curve_Target_High_Temp", '°C', False),
    ("Z2_Cool_Curve_Target_Low_Temp", '°C', False),
    ("Z2_Cool_Curve_Outside_High_Temp", '°C', False),
    ("Z2_Cool_Curve_Outside_Low_Temp", '°C', False),
    ("Room_Heater_Operations_Hours", 'h', True),
    ("DHW_Heater_Operations_Hours", 'h', True),
    ("Zones_State", None, False),
]

CLASSES = {"°C": SensorDeviceClass.TEMPERATURE, "W": SensorDeviceClass.POWER,
           "A": SensorDeviceClass.CURRENT, "Hz": SensorDeviceClass.FREQUENCY,
           "h": SensorDeviceClass.DURATION, "L/min": SensorDeviceClass.VOLUME_FLOW_RATE}


def cop(output, power):
    output, power = numeric(output), numeric(power)
    if output is None or power is None or output < 0 or power <= 0:
        return None
    return round(output / power, 2)


def delta(outlet, inlet):
    outlet, inlet = numeric(outlet), numeric(inlet)
    if outlet is None or inlet is None or min(outlet, inlet) <= -128:
        return None
    return round(outlet - inlet, 2)


def thermal(outlet, inlet, flow):
    diff, flow = delta(outlet, inlet), numeric(flow)
    if diff is None or flow is None or flow < 0:
        return None
    return round(4186 * flow * diff / 60)


def measurement(raw, unit):
    value = numeric(raw)
    if value is None or (unit == "°C" and value <= -128):
        return None
    if unit not in ("°C", "K") and value < 0:
        return None
    return value


class Sensor(Reading, SensorEntity):
    def __init__(self, data, key, topics, unit=None, icon=None, convert=None,
                 enabled=True, stats=True, expire=True, state_class=None):
        if convert is None:
            convert = lambda raw: measurement(raw, unit)
        super().__init__(data, key, topics, convert, enabled, expire)
        self._attr_native_unit_of_measurement = unit
        self._attr_icon = icon
        self._attr_device_class = CLASSES.get(unit)
        if stats:
            self._attr_state_class = state_class or (SensorStateClass.TOTAL_INCREASING
                                      if key.endswith(("_hours", "_counter"))
                                      else SensorStateClass.MEASUREMENT)

    @property
    def native_value(self):
        return self._value


async def async_setup_entry(hass, entry, async_add_entities):
    data = hass.data[DOMAIN][entry.entry_id]
    ext = entry.options.get(EXT, False)
    sensors = [Sensor(data, key, (topic.split("/")[-1],), unit, icon, expire=ext)
               for key, topic, unit, icon in SENSOR_DESCRIPTIONS]
    sensors.append(Sensor(data, "three_way_valve", ("ThreeWay_Valve_State",),
                          icon="mdi:pipe-valve", convert={"0": "home", "1": "water"}.get,
                          stats=False, expire=ext))
    if ext:
        model = entry.options.get("outdoor_model", "").strip()
        if model:
            sensors.append(Sensor(data, "heat_pump_model", (), convert=lambda: model, stats=False))
        for topic, unit, enabled in EXTRA:
            convert = None
            if topic in ("Heating_Mode", "Cooling_Mode"):
                convert = {"0": "compensation", "1": "direct"}.get
            elif topic == "Error":
                convert = lambda raw: raw[:100] or None
            sensors.append(Sensor(data, topic.lower(), (topic,), unit,
                                  convert=convert, enabled=enabled, stats=unit is not None))
        pipes = ("Main_Outlet_Temp", "Main_Inlet_Temp")
        sensors.extend([
            # HeishaOpt reads hourly min/max. Keep existing counter and text IDs intact.
            Sensor(data, "heishaopt_heater_hours", ("Room_Heater_Operations_Hours",),
                   "h", state_class=SensorStateClass.MEASUREMENT),
            Sensor(data, "heishaopt_valve", ("ThreeWay_Valve_State",),
                   convert={"0": 0, "1": 1}.get, state_class=SensorStateClass.MEASUREMENT),
            Sensor(data, "delta_t", pipes, "K", convert=delta),
            Sensor(data, "water_thermal_power", pipes + ("Pump_Flow",), "W", convert=thermal),
            Sensor(data, "cop_heat", ("Heat_Energy_Production", "Heat_Energy_Consumption"), convert=cop),
            Sensor(data, "cop_dhw", ("DHW_Energy_Production", "DHW_Energy_Consumption"), convert=cop),
        ])
    async_add_entities(sensors)
