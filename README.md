# LCD RPI Pico – hracia kocka

Elektronická hracia kocka pre Raspberry Pi Pico / Pico W a Waveshare Pico-LCD-1.44 (ST7735S, 128x128).

## Funkcia

- Stlačenie ktoréhokoľvek zo štyroch tlačidiel spustí hod.
- Na displeji sa rýchlo menia hodnoty 1 až 6.
- Animácia postupne spomaľuje.
- Po zastavení sa zobrazí výsledok pomocou bodiek ako na klasickej hracej kocke.
- V rohoch displeja sú označenia tlačidiel 1 až 4.

## Súbory

- `main.py` – štart aplikácie.
- `app.py` – ovládanie displeja, tlačidlá, animácia a generovanie hodu.

## Hardvér a GPIO

### LCD – SPI1

| Signál | GPIO |
|---|---:|
| DC | GP8 |
| CS | GP9 |
| SCK | GP10 |
| MOSI | GP11 |
| RST | GP12 |
| BL | GP13 |

### Tlačidlá

| Tlačidlo | GPIO |
|---|---:|
| KEY0 | GP15 |
| KEY1 | GP17 |
| KEY2 | GP2 |
| KEY3 | GP3 |

Tlačidlá sú zapojené ako aktívne LOW a používajú interné pull-up rezistory.

## Nahratie

Skopíruj `main.py` a `app.py` do koreňového adresára Pico. Po reštarte sa aplikácia spustí automaticky.

Projekt používa iba štandardné moduly MicroPythonu: `machine`, `time`, `random` a `framebuf`.
