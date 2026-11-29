# MKR1000 signal connections as a hardware block diagram
# (source: ABX00004 schematic and pinout, ATSAMW25 datasheet DS70005460A).
# Pin numbers of the WiFi connection are left out on purpose: finding them
# is an exercise in the bare-metal course (Module 14.1).
import sys
import schemdraw
import schemdraw.elements as elm

schemdraw.config(fontsize=13)


def box(x0, y0, x1, y1, text, dashed=False):
    r = elm.Rect(corner1=(x0, y0), corner2=(x1, y1)).theta(0).at((0, 0))
    if dashed:
        r.linestyle('--')
    if text:
        elm.Label().at(((x0 + x1) / 2, (y0 + y1) / 2)).label(text)


with schemdraw.Drawing(file=sys.argv[1], show=False) as d:
    # The module and the three chips inside it
    box(5.0, -4.0, 17.0, 4.6, '', dashed=True)
    elm.Label().at((11.0, 5.0)).label('ATSAMW25H18-MR510PB module')
    box(6.0, -3.0, 10.0, 3.0, 'SAMD21G18A\nCortex-M0+\n48 MHz max\n256 KiB flash\n32 KiB SRAM')
    box(13.0, 1.2, 16.4, 3.4, 'ATWINC1500\nWiFi 2.4 GHz')
    box(13.0, -2.6, 16.4, -0.6, 'ATECC508A\ncrypto')

    # Left: USB, crystal, SWD
    box(-3.6, 2.0, -0.8, 3.4, 'USB micro-B')
    elm.Line().at((-0.8, 2.7)).to((6.0, 2.7)).label('D+, D- (native USB)', loc='top')
    elm.Line().at((6.0, 0.9)).to((2.6, 0.9)).label('XIN32', loc='top')
    elm.Crystal().at((2.6, 0.9)).to((2.6, -0.7)).label('32.768 kHz', loc='top', ofst=0.15)
    elm.Line().at((2.6, -0.7)).to((6.0, -0.7)).label('XOUT32', loc='bottom')
    box(-3.6, -3.0, -0.8, -1.8, 'SWD pads')
    elm.Line().at((-0.8, -2.4)).to((6.0, -2.4)).label('SWDIO, SWCLK, RESET', loc='top')

    # Right: WiFi over SPI, crypto over I2C
    elm.Line().at((10.0, 2.3)).to((13.0, 2.3)).label('SPI + CS', loc='top')
    elm.Line().at((10.0, 1.6)).to((13.0, 1.6)).label('IRQ, RESET, CHIP_EN', loc='bottom')
    elm.Line().at((10.0, -1.6)).to((13.0, -1.6)).label('I2C (SDA, SCL)', loc='top')

    # Header: the I2C bus continues to the header pins, plus the other signals
    box(18.5, -6.6, 22.3, -4.2, 'Header pins')
    elm.Dot().at((11.5, -1.6))
    elm.Line().at((11.5, -1.6)).to((11.5, -4.8))
    elm.Line().at((11.5, -4.8)).to((18.5, -4.8)).label('same I2C bus', loc='top')
    elm.Line().at((8.0, -3.0)).to((8.0, -6.0))
    elm.Line().at((8.0, -6.0)).to((18.5, -6.0)).label('GPIO, ADC, DAC, UART, SPI', loc='top')
