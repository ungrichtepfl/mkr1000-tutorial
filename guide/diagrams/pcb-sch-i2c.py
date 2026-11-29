# I2C bus between the SAMD21 and the ATECC608B (PCB course Modules 4.1 and 7).
# Pull-up values are the learner's exercise.
import sys
import schemdraw
import schemdraw.elements as elm

schemdraw.config(fontsize=13, margin=0.6)
with schemdraw.Drawing(file=sys.argv[1], show=False) as d:
    mcu = elm.Ic(pins=[
        elm.IcPin(name='SDA', anchorname='sda', side='right', slot='2/2'),
        elm.IcPin(name='SCL', anchorname='scl', side='right', slot='1/2'),
    ], size=(3, 3), pinspacing=1.5).label('SAMD21\n(SERCOM\nas I2C)', loc='center')
    ecc = elm.Ic(pins=[
        elm.IcPin(name='SDA', anchorname='sda', side='left', slot='2/2'),
        elm.IcPin(name='SCL', anchorname='scl', side='left', slot='1/2'),
        elm.IcPin(name='VCC', anchorname='vcc', side='top', slot='1/1'),
        elm.IcPin(name='GND', anchorname='gnd', side='bottom', slot='1/1'),
    ], size=(3, 3), pinspacing=1.5).anchor('sda').at((mcu.sda.x + 12, mcu.sda.y)).label('U5\nATECC608B', loc='center')
    x1, x2 = mcu.sda.x + 3, mcu.sda.x + 5
    rail_y = mcu.sda.y + 4.5
    elm.Line().at(mcu.sda).to((ecc.sda.x, mcu.sda.y))
    elm.Line().at(mcu.scl).to((ecc.scl.x, mcu.scl.y))
    elm.Dot().at((x1, mcu.sda.y))
    elm.Dot().at((x2, mcu.scl.y))
    elm.Resistor().at((x1, mcu.sda.y)).to((x1, rail_y)).label('Rp1 ?', loc='bottom')
    elm.Resistor().at((x2, mcu.scl.y)).to((x2, rail_y)).label('Rp2 ?', loc='bottom')
    elm.Line().at((x1, rail_y)).to((ecc.vcc.x, rail_y))
    elm.Dot().at((x2, rail_y))
    elm.Line().at((ecc.vcc.x, rail_y)).to(ecc.vcc)
    elm.Vdd().at((x1, rail_y)).label('3.3 V')
    elm.Line().at(ecc.gnd).down(0.6)
    elm.Ground()
    # header pins on the same bus
    elm.Dot().at((x2 + 2.5, mcu.sda.y))
    elm.Line().down(3.5)
    elm.Dot(open=True, radius=0.14).label('SDA to\nheader', loc='bottom')
    elm.Dot().at((x2 + 4.5, mcu.scl.y))
    elm.Line().down(2)
    elm.Dot(open=True, radius=0.14).label('SCL to\nheader', loc='bottom')
