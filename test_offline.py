"""Offline smoke tests using HA and MQTT doubles, no network. Run from ZIP root."""
import asyncio, importlib, sys, inspect, json
from pathlib import Path
from types import ModuleType, SimpleNamespace as NS

def module(name, **kwargs):
    if '.' in name:
        parent, attr = name.rsplit('.',1)
        if parent not in sys.modules:
            module(parent)
    mod = sys.modules[name] = ModuleType(name)
    vars(mod).update(kwargs)
    if '.' in name:
        setattr(sys.modules[parent],attr,mod)
    return mod

class Entity:
    async def async_added_to_hass(self): pass
    async def async_get_last_state(self): return None
    def async_on_remove(self,fn): cleanup.append(fn)
    def async_write_ha_state(self): pass
    @property
    def name(self): return self._attr_name

class Flow:
    def __init_subclass__(cls, **kw): pass
    def async_show_form(self,**kw): return kw
    def async_create_entry(self,**kw): return kw

module('voluptuous',Schema=lambda x:x,Required=lambda x,**kw:x,Optional=lambda x,**kw:x,
       All=lambda *a:a,Length=lambda **kw:None)
module('homeassistant.config_entries',ConfigEntry=object,ConfigFlow=Flow,OptionsFlow=Flow)
module('homeassistant.core',HomeAssistant=object,callback=lambda f:f)
module('homeassistant.helpers.entity',DeviceInfo=dict)
module('homeassistant.helpers.entity_platform',AddEntitiesCallback=object)
module('homeassistant.helpers.event',async_track_time_interval=lambda *a:lambda:None)
module('homeassistant.helpers.restore_state',RestoreEntity=type('RestoreEntity',(Entity,),{}))
module('homeassistant.const', CONF_NAME='name',UnitOfTemperature=NS(CELSIUS='°C'),
       UnitOfTime=NS(HOURS='h'),UnitOfPower=NS(WATT='W'),UnitOfElectricCurrent=NS(AMPERE='A'),
       UnitOfElectricPotential=object,UnitOfFrequency=NS(HERTZ='Hz'),PERCENTAGE='%',REVOLUTIONS_PER_MINUTE='rpm')
for domain in ('climate','sensor','binary_sensor','switch','number','select'):
    cls=domain.title().replace('_','')+'Entity'
    module('homeassistant.components.'+domain,**{cls:type(cls,(Entity,),{})})
module('homeassistant.components.climate.const',HVACMode=NS(OFF='off',HEAT_COOL='heat_cool'),ClimateEntityFeature=NS(PRESET_MODE=1))
from homeassistant.components import sensor,binary_sensor
sensor.SensorDeviceClass=NS(**{key:key for key in 'TEMPERATURE FREQUENCY POWER CURRENT DURATION VOLUME_FLOW_RATE'.split()})
sensor.SensorStateClass=NS(MEASUREMENT='measurement',TOTAL_INCREASING='total_increasing')
binary_sensor.BinarySensorDeviceClass=NS(CONNECTIVITY='connectivity')
cleanup,subs,writes=[],[],[]
async def subscribe(hass,topic,fn,**kw):
    subs.append((topic,fn))
    return lambda:subs.remove((topic,fn))
async def publish(hass,topic,payload,qos=0,retain=False):
    writes.append((topic,payload,retain))
module('homeassistant.components.mqtt',async_subscribe=subscribe,async_publish=publish)
async def send(key,value):
    topic='panasonic_heat_pump/sdc/'+key
    for sub,fn in subs:
        if sub==topic or sub=='panasonic_heat_pump/sdc/+':
            ret=fn(NS(topic=topic,payload=str(value),retain=False))
            if inspect.isawaitable(ret):await ret

async def run(pkg,extended):
    integration=importlib.import_module(pkg)
    flow=importlib.import_module(pkg+'.config_flow')
    entry=NS(entry_id='pump',data={'name':'Test HP'},options={'heishaopt':extended,'outdoor_model':'WH-TEST'},
             async_on_unload=cleanup.append,add_update_listener=lambda fn:lambda:None)
    if hasattr(flow,'Options'):
        options=flow.Options()
        options.config_entry=entry
        schema = (await options.async_step_init())['data_schema']
        assert schema == {'heishaopt': bool, 'outdoor_model': str}
        saved = await options.async_step_init({'heishaopt': True, 'outdoor_model': ' wh-test '})
        assert saved['data']['outdoor_model'] == 'WH-TEST'
        assert (await options.async_step_init({'heishaopt': False}))['data']['outdoor_model'] == ''
        invalid = await options.async_step_init({'heishaopt': True, 'outdoor_model': 'X'*61})
        assert invalid['errors']['outdoor_model'] == 'model_too_long'
    ent={}
    async def setup(entry,platforms):
        for domain in platforms:
            platform=importlib.import_module(pkg+'.'+domain)
            entities=[]
            await platform.async_setup_entry(hass,entry,entities.extend)
            for e in entities:
                key=domain+'.'+e._attr_unique_id.removeprefix('test_hp_')
                assert key not in ent,key
                ent[key]=e
                if extended:
                    await e.async_added_to_hass()
    hass=NS(data={},config_entries=NS(async_forward_entry_setups=setup))
    await integration.async_setup_entry(hass,entry)
    ids={(k,e._attr_unique_id) for k,e in ent.items()}
    print(pkg,extended,len(ids),'entities')
    if extended:
        assert sum(not getattr(e,"_attr_entity_registry_enabled_default",True) for e in ent.values()) == 44
        assert not writes
        for key,value in dict(Main_Outlet_Temp=32,Main_Inlet_Temp=27,Pump_Flow=12,
                              Heat_Energy_Consumption=1000,Heat_Energy_Production=3400,
                              DHW_Energy_Consumption=0,DHW_Energy_Production=0,Outside_Temp=-6.5,
                              Defrosting_State=1,Heating_Mode=1,Heatpump_State=1,Operating_Mode_State=4).items():
            await send(key,value)
        def val(key):return ent['sensor.'+key].native_value
        assert val('cop_heat')==3.4 and val('cop_dhw') is None
        assert val('water_thermal_power')==4186 and val('delta_t')==5
        assert val('outside_temperature')==-6.5 and val('heating_mode')=='direct'
        for key in ("heat_energy_production", "heat_energy_consumption", "dhw_energy_production",
                    "main_outlet_temperature", "main_inlet_temperature", "pump_flow",
                    "compressor_frequency", "outside_temperature", "pump_speed",
                    "heishaopt_heater_hours", "heishaopt_valve"):
            assert ent["sensor."+key]._attr_state_class == "measurement", key
        assert ent["sensor.room_heater_operations_hours"]._attr_state_class == "total_increasing"
        for hours in (995, 996):
            await send("Room_Heater_Operations_Hours", hours)
            assert val("heishaopt_heater_hours") == val("room_heater_operations_hours") == hours
        for code, label in ((0, "home"), (1, "water")):
            await send("ThreeWay_Valve_State", code)
            assert val("heishaopt_valve") == code and val("three_way_valve") == label
        await send("ThreeWay_Valve_State", -1)
        await send("Room_Heater_Operations_Hours", "unknown")
        assert val("heishaopt_valve") is None and val("heishaopt_heater_hours") is None
        assert val('heat_pump_model')=='WH-TEST'
        assert ent['binary_sensor.defrosting_state'].is_on
        assert ent['switch.heatpump_state']._attr_is_on
        assert ent['select.operating_mode']._attr_current_option=='Heat+DHW'
        assert ent['climate.climate']._attr_preset_mode=='heat_water'
        await send('Heat_Energy_Consumption','nan')
        assert val('cop_heat') is None
        await send('Main_Outlet_Temp','-128')
        assert val('delta_t') is None
        assert not writes
        await ent['select.operating_mode'].async_select_option('DHW')
        await ent['switch.heatpump_state'].async_turn_off()
        await ent['number.z1_heat'].async_set_native_value(-2)
        assert writes==[('panasonic_heat_pump/'+t,v,False) for t,v in [('SetOperationMode','3'),('SetHeatpump','0'),('SetZ1HeatRequestTemperature','-2')]]
        try:await ent['number.z1_heat'].async_set_native_value(35)
        except ValueError:pass
        else:raise AssertionError
        hub=hass.data['panasonic_heatpump']['pump']['hub']
        hub.last-=901
        hub.samples['Outside_Temp']=(hub.last,'-6.5')
        hub.expire(None)
        assert val('outside_temperature') is None and not ent['binary_sensor.telemetry_online'].is_on
        for e in ent.values():
            if hasattr(e,'async_will_remove_from_hass'): await e.async_will_remove_from_hass()
    while cleanup:cleanup.pop()()
    assert not subs
    return ids

async def main():
    pkg='custom_components.panasonic_heatpump'
    for f in Path('custom_components').rglob('*.json'):json.loads(f.read_text())
    old=await run(pkg,False)
    if len(sys.argv)>1:
        assert old==await run(sys.argv[1],False)
    assert old < await run(pkg,True)
    print('PASS')
asyncio.run(main())
