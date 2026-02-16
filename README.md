# Hot Hoymiles Modbus (HACS)

Custom Integration fuer Home Assistant, die Input-Register aus der "Technical Note - Energy Storage MODBUS Protocol Map V1.5" ausliest und als Sensoren bereitstellt.

## Features
- Liest Input Registers (Function 04) via Modbus TCP oder Modbus RTU.
- Erstellt Sensoren fuer alle bekannten Register.
- Unterstuetzt 16/32/64-bit Register, Wort- und Byte-Order.
- Modell-Filter fuer G1/G2 vs G3 (abweichende Registerbreite bei Batterie-Strom).

## Installation (HACS)
1. HACS oeffnen.
2. Integrations oeffnen.
3. Drei-Punkte-Menue (oben rechts) -> Custom repositories.
4. Repository-URL eintragen und Kategorie "Integration" waehlen.
5. Integration installieren.
6. Home Assistant neu starten.

## Installation (manuell)
1. Ordner `custom_components/hot_hoymiles_modbus` nach Home Assistant kopieren.
2. Home Assistant neu starten.
3. Settings -> Devices & Services -> Add Integration -> "Hot Hoymiles Modbus".

## Konfiguration
- TCP: Host, Port, Unit ID
- Seriell (RTU): Port, Baudrate, Parity, Stopbits, Bytesize, Unit ID
- Address Offset: 0 (Standard laut Doku) oder 1, falls das Geraet 1-basiert adressiert
- Model: `auto`, `g1g2`, `g3` (wegen unterschiedlicher Registerbreite fuer Batterie-Strom)
- Word/Byte Order: Standard `big`/`big`, falls Werte vertauscht wirken

## Optionen
Die wichtigsten Optionen koennen nachtraeglich im Options-Dialog geaendert werden:
- Unit ID
- Polling-Intervall
- Timeout
- Address Offset
- Model
- Word/Byte Order

## Hinweise
- Es werden ausschliesslich Input Registers (Function 04) gelesen.
- Register mit 32/64-bit werden automatisch zusammengesetzt.
- Bei Wechsel von `whatsie_energy_storage` auf `hot_hoymiles_modbus` muss die Integration neu hinzugefuegt werden (neue Domain).

## Support
Fehler oder Feature-Requests bitte im Issue Tracker melden:
- https://git.hotsystems.at/thomas/hot-hoymiles-modbus/issues

## Entwicklung
CI prueft grundlegende Kompatibilitaet mit Home Assistant (hassfest) und fuehrt simple Strukturchecks aus.
