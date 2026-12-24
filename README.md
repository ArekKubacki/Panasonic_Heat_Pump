# Panasonic Heat Pump

![Ikona integracji](custom_components/panasonic_heatpump/brand/icon.png)

[Ostatnie wydanie](https://github.com/ArekKubacki/Panasonic_Heat_Pump/releases/latest) · [Wszystkie wersje](https://github.com/ArekKubacki/Panasonic_Heat_Pump/releases)

Integracja Home Assistant dla pomp Panasonic Aquarea z modułem CZ-TAW1 i GoHeishaMon (lsochanowski). Korzysta z MQTT. Odczyty pobiera z `panasonic_heat_pump/sdc/+`, a polecenia wysyła do `panasonic_heat_pump/Set…`.

## Instalacja ręczna

1. Skonfiguruj MQTT w Home Assistant i sprawdź, czy docierają odczyty z pompy.
2. Pobierz repozytorium i skopiuj katalog `custom_components/panasonic_heatpump` do `/config/custom_components/`. Przy aktualizacji najpierw zrób kopię zapasową.
3. Uruchom ponownie Home Assistant. Przy pierwszej instalacji dodaj **Panasonic Heat Pump Integration** w ustawieniach urządzeń i usług. Przy aktualizacji zachowaj istniejący wpis.

## HeishaOpt

Od wersji 2.0.2 w polach godzin pracy grzałki i zaworu trójdrogowego użyj odpowiednio końcówek `heishaopt_heater_hours` oraz `heishaopt_valve`. Są to odrębne pomiary ze statystykami dla HeishaOpt.

W opcjach integracji włącz **Rozszerzoną kompatybilność z HeishaOpt** i przypisz źródła ręcznie. Zalecany jest tryb `shadow`. Aktywne sterowanie przez HeishaOpt nie zostało zweryfikowane. Nastawa od −5 do +5°C służy do korekty krzywej grzewczej.

[Instrukcja aktualizacji i tabela źródeł](INSTRUKCJA_PL.md)

## Testy

Uruchom `python test_offline.py` z głównego katalogu repozytorium. Test symuluje HA i MQTT bez połączenia z pompą.
