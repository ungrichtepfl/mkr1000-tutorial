# I2C bus: open-drain lines with pull-up resistors (bare-metal Appendix C.2)
import sys
import schemdraw
import schemdraw.elements as elm

schemdraw.config(fontsize=13)
DEVICES = ['SAMD21 (master)', 'ATECC508A (0x60)', 'sensor (slave)']
with schemdraw.Drawing(file=sys.argv[1], show=False) as d:
    elm.Vdd().label('3.3 V')
    elm.Line().right(1.2)
    d.push()
    elm.Resistor().down(2.5).label('Rp', loc='bottom')
    sda = elm.Dot()
    d.pop()
    elm.Line().right(1.2)
    elm.Resistor().down(2.5).label('Rp', loc='bottom')
    elm.Line().down(1)
    scl = elm.Dot()
    sda_y, scl_y = sda.center[1], scl.center[1]
    end = sda.center[0] + 15
    elm.Line().at(sda.center).to((end, sda_y)).label('SDA', loc='right')
    elm.Line().at(scl.center).to((end, scl_y)).label('SCL', loc='right')
    for i, name in enumerate(DEVICES):
        x = sda.center[0] + 3.5 + 4.2 * i
        ic = elm.Ic(pins=[elm.IcPin(name='SDA', anchorname='sda', side='top', slot='1/2'),
                          elm.IcPin(name='SCL', anchorname='scl', side='top', slot='2/2')],
                    pinspacing=1, w=2.4, h=1.2, plblsize=11) \
            .theta(0).label(name, loc='bottom', ofst=0.2).at((x, scl_y - 1.5)).anchor('sda')
        elm.Line().at(ic.sda).to((ic.sda[0], sda_y))
        elm.Dot().at((ic.sda[0], sda_y))
        elm.Line().at(ic.scl).to((ic.scl[0], scl_y))
        elm.Dot().at((ic.scl[0], scl_y))
