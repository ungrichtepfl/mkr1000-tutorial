# Target board: subsystems and how they connect (PCB course Module 1).
# Shaded: power blocks. White: 3.3 V logic blocks.
import sys
import schemdraw
import schemdraw.elements as elm

schemdraw.config(fontsize=13)
POWER = '#fde9d9'


def box(x0, y0, x1, y1, text, fill=None):
    r = elm.Rect(corner1=(x0, y0), corner2=(x1, y1)).theta(0).at((0, 0))
    if fill:
        r.fill(fill)
    elm.Label().at(((x0 + x1) / 2, (y0 + y1) / 2)).label(text)


with schemdraw.Drawing(file=sys.argv[1], show=False) as d:
    # Power chain
    box(0.0, 5.2, 3.4, 7.2, 'USB-C\nCC: 2x Rd\nESD', POWER)
    box(5.5, 5.2, 8.9, 7.2, 'Power path\nUSB/VIN or\nbattery', POWER)
    box(11.0, 5.2, 14.2, 7.2, 'LiPo\ncharger', POWER)
    box(16.2, 5.2, 19.8, 7.2, 'Cell protection\n(over-discharge)', POWER)
    box(21.8, 5.2, 24.8, 7.2, 'LiPo cell\n(JST 2-pin)', POWER)
    box(0.0, 3.0, 3.4, 4.4, 'VIN pin\n(optional)', POWER)
    box(5.5, 1.4, 8.9, 2.8, '3.3 V\nregulator', POWER)

    elm.Line().at((3.4, 6.6)).to((5.5, 6.6)).label('VBUS', loc='top')
    elm.Line().at((3.4, 3.7)).to((4.6, 3.7))
    elm.Line().at((4.6, 3.7)).to((4.6, 5.8))
    elm.Line().at((4.6, 5.8)).to((5.5, 5.8))
    elm.Line().at((8.9, 6.6)).to((11.0, 6.6))
    elm.Line().at((14.2, 6.6)).to((16.2, 6.6)).label('charge', loc='top')
    elm.Line().at((19.8, 6.2)).to((21.8, 6.2))
    elm.Line().at((18.0, 5.2)).to((18.0, 4.4))
    elm.Line().at((18.0, 4.4)).to((8.2, 4.4)).label('battery', loc='top')
    elm.Line().at((8.2, 4.4)).to((8.2, 5.2))
    elm.Line().at((6.5, 5.2)).to((6.5, 2.8))

    # 3V3 rail to the logic blocks
    elm.Line().at((7.2, 1.4)).to((7.2, 0.6))
    elm.Line().at((7.2, 0.6)).to((23.1, 0.6)).label('3V3', loc='top')
    for x, y in [(11.0, -0.6), (18.0, -1.2)]:
        elm.Dot().at((x, 0.6))
        elm.Line().at((x, 0.6)).to((x, y))
    elm.Line().at((23.1, 0.6)).to((23.1, -1.6))

    # Logic blocks
    box(8.5, -4.0, 13.5, -0.6, 'ATSAMD21G18A\n+ decoupling\n+ VDDANA filter')
    box(16.0, -3.4, 20.0, -1.2, 'WiFi module\nWINC1500 (SPI) or\nESP32-C3 (UART)')
    box(21.6, -3.4, 24.6, -1.6, 'ATECC608B')
    box(1.8, -1.7, 6.2, -0.6, '32.768 kHz crystal')
    box(1.8, -3.1, 6.2, -2.0, 'Reset RC + button')
    box(1.8, -4.5, 6.2, -3.4, 'SWD header')
    box(11.0, -6.8, 13.8, -5.8, 'Headers')
    box(15.0, -6.8, 17.6, -5.8, 'LEDs')

    elm.Line().at((6.2, -1.15)).to((8.5, -1.15))
    elm.Line().at((6.2, -2.55)).to((8.5, -2.55))
    elm.Line().at((6.2, -3.95)).to((8.5, -3.95))
    elm.Line().at((13.5, -2.0)).to((16.0, -2.0)).label('SPI or UART,\nreset, IRQ', loc='top')
    elm.Line().at((13.5, -3.7)).to((23.1, -3.7)).label('I2C', loc='bottom')
    elm.Line().at((23.1, -3.7)).to((23.1, -3.4))
    elm.Line().at((12.4, -4.0)).to((12.4, -5.8))
    elm.Line().at((13.1, -4.0)).to((13.1, -4.8))
    elm.Line().at((13.1, -4.8)).to((16.3, -4.8))
    elm.Line().at((16.3, -4.8)).to((16.3, -5.8))

    # USB data from the connector to the MCU
    elm.Line().at((0.0, 6.6)).to((-1.0, 6.6))
    elm.Line().at((-1.0, 6.6)).to((-1.0, -5.3)).label('D+/D-', loc='bottom')
    elm.Line().at((-1.0, -5.3)).to((10.0, -5.3))
    elm.Line().at((10.0, -5.3)).to((10.0, -4.0))
