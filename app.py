"""
Electronic dice for Waveshare Pico-LCD-1.44 (ST7735S), 128x128.
Any of the four onboard buttons starts a 1-6 dice roll.
"""
import time
import random
import framebuf
from machine import Pin, SPI, PWM


# Waveshare Pico-LCD-1.44 display pins (SPI1).
LCD_DC = 8
LCD_CS = 9
LCD_SCK = 10
LCD_MOSI = 11
LCD_RST = 12
LCD_BL = 13

# Onboard buttons, active LOW.
BUTTON_PINS = (15, 17, 2, 3)

WIDTH = 128
HEIGHT = 128

# RGB565 colours.
BLACK = 0x0000
WHITE = 0xFFFF
NAVY = 0x000F
BLUE = 0x07FF
YELLOW = 0xFFE0
GRAY = 0x8410


class LCD144(framebuf.FrameBuffer):
    def __init__(self):
        self.cs = Pin(LCD_CS, Pin.OUT)
        self.rst = Pin(LCD_RST, Pin.OUT)
        self.dc = Pin(LCD_DC, Pin.OUT)
        self.cs(1)
        self.dc(1)

        self.spi = SPI(
            1, 10000000, polarity=0, phase=0,
            sck=Pin(LCD_SCK), mosi=Pin(LCD_MOSI), miso=None
        )

        self.buffer = bytearray(WIDTH * HEIGHT * 2)
        super().__init__(self.buffer, WIDTH, HEIGHT, framebuf.RGB565)

        self.backlight = PWM(Pin(LCD_BL))
        self.backlight.freq(1000)
        self.backlight.duty_u16(45000)

        self._init_display()

    def _cmd(self, value):
        self.cs(1)
        self.dc(0)
        self.cs(0)
        self.spi.write(bytearray((value,)))
        self.cs(1)

    def _data(self, value):
        self.cs(1)
        self.dc(1)
        self.cs(0)
        self.spi.write(bytearray((value,)))
        self.cs(1)

    def _init_display(self):
        self.rst(1)
        time.sleep_ms(20)
        self.rst(0)
        time.sleep_ms(20)
        self.rst(1)
        time.sleep_ms(120)

        self._cmd(0x36)
        self._data(0x70)
        self._cmd(0x3A)
        self._data(0x05)

        self._cmd(0xB1)
        for value in (0x01, 0x2C, 0x2D):
            self._data(value)
        self._cmd(0xB2)
        for value in (0x01, 0x2C, 0x2D):
            self._data(value)
        self._cmd(0xB3)
        for value in (0x01, 0x2C, 0x2D, 0x01, 0x2C, 0x2D):
            self._data(value)
        self._cmd(0xB4)
        self._data(0x07)
        self._cmd(0xC0)
        for value in (0xA2, 0x02, 0x84):
            self._data(value)
        self._cmd(0xC1)
        self._data(0xC5)
        self._cmd(0xC2)
        for value in (0x0A, 0x00):
            self._data(value)
        self._cmd(0xC3)
        for value in (0x8A, 0x2A):
            self._data(value)
        self._cmd(0xC4)
        for value in (0x8A, 0xEE):
            self._data(value)
        self._cmd(0xC5)
        self._data(0x0E)

        self._cmd(0xE0)
        for value in (
            0x0F, 0x1A, 0x0F, 0x18, 0x2F, 0x28, 0x20, 0x22,
            0x1F, 0x1B, 0x23, 0x37, 0x00, 0x07, 0x02, 0x10
        ):
            self._data(value)
        self._cmd(0xE1)
        for value in (
            0x0F, 0x1B, 0x0F, 0x17, 0x33, 0x2C, 0x29, 0x2E,
            0x30, 0x30, 0x39, 0x3F, 0x00, 0x07, 0x03, 0x10
        ):
            self._data(value)

        self._cmd(0xF0)
        self._data(0x01)
        self._cmd(0xF6)
        self._data(0x00)
        self._cmd(0x11)
        time.sleep_ms(120)
        self._cmd(0x29)

    def show(self):
        self._cmd(0x2A)
        for value in (0x00, 0x01, 0x00, 0x80):
            self._data(value)
        self._cmd(0x2B)
        for value in (0x00, 0x02, 0x00, 0x82):
            self._data(value)
        self._cmd(0x2C)
        self.cs(1)
        self.dc(1)
        self.cs(0)
        self.spi.write(self.buffer)
        self.cs(1)


def fill_circle(display, cx, cy, radius, colour):
    """Draw a filled circle using horizontal lines."""
    rr = radius * radius
    for dy in range(-radius, radius + 1):
        dx = int((rr - dy * dy) ** 0.5)
        display.hline(cx - dx, cy + dy, dx * 2 + 1, colour)


def draw_button_numbers(display):
    """Small corner labels identify the four buttons."""
    display.text("1", 4, 4, YELLOW)
    display.text("2", 116, 4, YELLOW)
    display.text("3", 4, 116, YELLOW)
    display.text("4", 116, 116, YELLOW)


def draw_dice(display, value, rolling=False):
    display.fill(NAVY)
    draw_button_numbers(display)

    # Dice body.
    display.fill_rect(27, 24, 74, 80, WHITE)
    display.rect(27, 24, 74, 80, BLUE)

    # Pip positions in a traditional dice layout.
    left = 45
    right = 83
    top = 43
    middle = 64
    bottom = 85

    positions = {
        1: ((64, 64),),
        2: ((left, top), (right, bottom)),
        3: ((left, top), (64, 64), (right, bottom)),
        4: ((left, top), (right, top), (left, bottom), (right, bottom)),
        5: ((left, top), (right, top), (64, 64),
            (left, bottom), (right, bottom)),
        6: ((left, top), (right, top), (left, middle),
            (right, middle), (left, bottom), (right, bottom))
    }

    for x, y in positions[value]:
        fill_circle(display, x, y, 6, BLACK)

    if rolling:
        display.text("HODIM...", 43, 109, WHITE)
    else:
        display.text("HOD KOCKOU", 34, 109, WHITE)

    display.show()


def button_pressed(buttons):
    for button in buttons:
        if button.value() == 0:
            return True
    return False


def wait_for_release(buttons):
    # Prevent a held button from starting another roll immediately.
    while button_pressed(buttons):
        time.sleep_ms(20)
    time.sleep_ms(40)


def roll_dice(display):
    # Short intervals at the beginning, progressively longer near the end.
    delays = (
        35, 40, 45, 50, 55, 60, 70, 80,
        95, 110, 130, 155, 185, 220, 260, 310, 370
    )

    result = 1
    for delay in delays:
        result = random.randint(1, 6)
        draw_dice(display, result, True)
        time.sleep_ms(delay)

    # Keep the last animated value as the final result so the dice
    # does not visibly jump to a different number after slowing down.
    draw_dice(display, result, False)
    print("Dice result:", result)
    return result


def run():
    print("Pico LCD electronic dice starting")

    display = LCD144()
    buttons = [Pin(pin, Pin.IN, Pin.PULL_UP) for pin in BUTTON_PINS]

    random.seed(time.ticks_us())

    draw_dice(display, 6, False)
    print("Ready - press any button (KEY0..KEY3)")

    while True:
        if button_pressed(buttons):
            wait_for_release(buttons)
            print("Rolling...")
            roll_dice(display)

        time.sleep_ms(20)
