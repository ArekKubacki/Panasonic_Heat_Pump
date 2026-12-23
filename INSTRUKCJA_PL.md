# Panasonic Heat Pump Integration 2.0.2

Pakiet dla CZ-TAW1 z GoHeishaMon lsochanowski i dotychczasową konfiguracją MQTT. Zachowuje domenę panasonic_heatpump oraz identyfikatory 34 encji z przesłanej wersji. HeishaOpt i firmware pozostają bez zmian.

## Aktualizacja w Home Assistant

1. Zrób kopię zapasową HA. Zachowaj też kopię katalogu /config/custom_components/panasonic_heatpump poza custom_components. Nie usuwaj wpisu integracji z HA.
2. Rozpakuj ZIP. Skopiuj zawartość custom_components/panasonic_heatpump do /config/custom_components/panasonic_heatpump/ z nadpisaniem plików. Plik manifest.json ma leżeć bezpośrednio w tym katalogu. Zostaw inne własne pliki tłumaczeń, jeśli ich używasz. Instrukcja i test nie są częścią integracji.
3. Uruchom ponownie Home Assistant. Istniejąca nazwa urządzenia musi pozostać bez zmian. Nie dodawaj drugiego wpisu dla tej samej pompy.
4. W Ustawienia → Urządzenia i usługi → Panasonic Heat Pump Integration → Konfiguruj włącz „Rozszerzona kompatybilność z HeishaOpt”. Opcjonalnie wpisz dokładny model jednostki zewnętrznej z tabliczki pompy. CZ-TAW1 jest oznaczeniem adaptera. Pole modelu tworzy czujnik tekstowy z wartością wpisaną ręcznie.
5. Zapisz i poczekaj na pełny cykl publikacji MQTT. W przykładowym config.example GoHeishaMon ForceRefreshTime wynosi 300 s. Sprawdź wartości w Narzędzia deweloperskie → Stany. W razie problemów sprawdź nasłuch panasonic_heat_pump/sdc/# w MQTT i dziennik HA.
6. W HeishaOpt wybierz tryb shadow. Pomiń wybór urządzenia HeishaMon, jeśli pole jest opcjonalne. Włącz zaawansowaną konfigurację źródeł lub przejdź do kroku brakujących źródeł. Przypisz encje według tabeli. Pole adresu WWW HeishaMon pozostaw puste. Jeżeli dana wersja wymaga urządzenia lub zgłasza blokadę, pozostaw sterowanie wyłączone.

## Źródła w HeishaOpt

Nazwy poniżej są końcówkami identyfikatorów lub nazw encji. HA może dodać nazwę Twojej pompy, zmienić pisownię lub zachować nazwę nadaną wcześniej. Puste pola opcjonalne pozostaw puste. Sprawdź jednostki po stronie HA.

| Pole | Źródło w HA |
|---|---|
| room | Twój czujnik temperatury w domu ze statystykami, °C |
| heat_power | sensor …heat_energy_production, W |
| elec_power | sensor …heat_energy_consumption, W |
| outlet | sensor …main_outlet_temperature, °C |
| outdoor_hp | sensor …outside_temperature, °C |
| outdoor (0.27.0) | temperatura zewnętrzna, np. …outside_temperature |
| weather (0.27.0) | własna encja weather z prognozą |
| price | źródło cen zgodne z HeishaOpt. W 0.27.0 wymagane, w wersji rozwojowej zależy od taryfy |
| inlet | sensor …main_inlet_temperature |
| pump_flow | sensor …pump_flow, L/min |
| compressor_freq | sensor …compressor_frequency, Hz |
| dhw_power | sensor …dhw_energy_production, W |
| defrost | binary_sensor …defrosting_state |
| pump_speed | sensor …pump_speed |
| heater_on | binary_sensor …internal_heater_state |
| ext_heater_on | binary_sensor …external_heater_state |
| heater_hours | sensor …heishaopt_heater_hours (h, statystyki minimum i maksimum) |
| three_way_valve | sensor …heishaopt_valve (0 = CO, 1 = CWU) |
| outdoor_pipe | sensor …outside_pipe_temp |
| tank_temp | sensor …current_dhw_temperature |
| tank_elec | sensor …dhw_energy_consumption |
| error | sensor …error |
| model | …heat_pump_model tylko gdy wersja rozpoznaje ten tekst. Jeśli dostępny jest wybór modelu, potwierdź dokładny model ręcznie |

W 0.27.0 wymagane są room, outdoor, weather, price, heat_power, elec_power, outlet. W analizowanej wersji dev wymagane są room, heat_power, elec_power, outlet, outdoor_hp i dla taryfy dynamicznej price. W tej wersji prognoza pochodzi z Open-Meteo. Nie wymuszaj doboru podobnego modelu. Po aktualizacji sprawdź mapowanie i ewentualne nowe pola. Pełne statystyki pojawiają się z czasem.

## Statystyki od 2.0.2

Po aktualizacji zrestartuj HA i w HeishaOpt wybierz ponowną konfigurację źródeł. Zmień heater_hours i three_way_valve zgodnie z tabelą. Te odczyty korzystają z tych samych tematów MQTT. Oryginalny licznik room_heater_operations_hours i tekstowy three_way_valve zachowują swoje identyfikatory i klasy. Nie zmieniaj ich przez customize.

Nowe encje zaczynają gromadzić własną historię od pierwszych odczytów. W Narzędziach deweloperskich → Statystyki sprawdź, czy po pełnej godzinie pomiarów i agregacji pojawiły się dane. Jeżeli ich brakuje, sprawdź filtry Recorder oraz jednostki i bieżące wartości encji. Powiadomienie HeishaOpt może zostać do następnego dopasowania modelu.

## Granice sterowania

Pakiet przygotowuje źródła do monitorowania i planowania. Nie uruchamia automatycznego sterowania. Tryb shadow dotyczy HeishaOpt. Ręczne polecenia z HA nadal działają na rzeczywiste urządzenie.

- switch …heatpump_state steruje całą pompą przez SetHeatpump. Dotychczasowy switch …pump dotyczy pompy obiegowej. Nie zamieniaj ich miejscami.
- select …operating_mode i dotychczasowe presety climate korzystają z SetOperationMode. Wskazania Auto podczas chłodzenia i grzania są grupowane jako Auto lub Auto+DHW.
- Nie przypisuj …heat_temp (unique_id zakończony z1_heat) jako water_target_set. To dotychczasowa korekta krzywej od −5 do +5°C. Nie jest zadaniem bezwzględnej temperatury wody. Nie używaj tej korekty w Direct. Odczyt …heating_mode pokazuje compensation albo direct.
- Na czas prób pozostaw pola sterujące HeishaOpt puste, w tym heatpump_switch, operating_mode, tank_target, force_dhw i pump_duty_set. Nie potwierdzono zgodności reguł awaryjnych, API, modelu ani funkcji zapisu z HeishaOpt. Ustawienie shadow weryfikuj przed ponowną konfiguracją istniejącego wpisu.
- W kodzie lsochanowski nie znalazłem obsługi zapisu maksymalnego wysterowania ani wiarygodnego dekodowania TOP92. Stary max_pump_duty może pozostać unknown. Dotychczasowe SetPump oraz SetHeatingOffOutdoorTemp również zależą od konkretnej kompilacji. Sprawdzaj potwierdzenie na sterowniku.

## Odczyty i diagnostyka

- Opcja rozszerzeń jest początkowo wyłączona. Dodaje 28 domyślnie aktywnych encji oraz opcjonalny model i 44 dodatkowe odczyty wyłączone w rejestrze HA. Włączaj je pojedynczo zależnie od wyposażenia pompy.
- Po włączeniu rozszerzeń sensory telemetryczne i statusy binarne tracą wartość po 15 minutach bez świeżej próbki danego parametru. Sprawdzenie następuje co 30 s. telemetry_online wskazuje, czy w tym czasie przyszła jakakolwiek bieżąca wiadomość z gałęzi sdc. Komunikaty retained nie odświeżają tych pomiarów. Jeżeli ForceRefreshTime wynosi co najmniej 900 s, mogą pojawiać się luki. Nie traktuj telemetry_online jako blokady wyjść.
- cop_heat i cop_dhw dzielą ostatnią moc oddawaną przez pobieraną w danym trybie. Brak danych, ujemna moc lub pobór równy zero dają unknown. Odczyty mają skok 200 W w analizowanym kodzie GoHeishaMon i przychodzą osobno. Chwilowe COP może się wahać. Nie jest to pomiar sezonowy.
- delta_t = zasilanie − powrót w K. water_thermal_power = 4186 × przepływ [L/min] × delta_t / 60 w W dla czystej wody. Wynik może być ujemny podczas chłodzenia lub odszraniania. Dla glikolu jest przybliżony.
- Statystyki pomiarów i liczników są zbierane od aktualizacji, jeśli Recorder ich nie wyklucza. Zachowanie starych ID nie uzupełnia dawnych statystyk.

## Cofnięcie i testy

Wyłącz opcję rozszerzeń, aby wrócić do podstawowego zestawu. Aby przywrócić cały stary kod, wyłącz opcję, zastąp katalog kopią zapasową i zrestartuj HA. Nie kasuj wpisu integracji.

Test offline z katalogu rozpakowanego ZIP uruchom poleceniem python test_offline.py. Test używa atrap HA i MQTT. Nie nawiązuje połączeń z pompą. Porównanie z wersją 1.0 wykonano osobno na oryginalnym katalogu. Test nie zastępuje uruchomienia na HAOS.

## Kod odniesienia

- https://github.com/lsochanowski/GoHeishaMon/blob/master/taw2mqtt.go
- https://github.com/Heronimonimo/HeishaOpt/blob/v0.27.0/custom_components/wp_optimizer/config_flow.py
- https://github.com/Heronimonimo/HeishaOpt/blob/dev/custom_components/wp_optimizer/config_flow.py
- https://github.com/Heronimonimo/HeishaOpt/blob/dev/docs/getting-started.md
