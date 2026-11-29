# SAMD21 supply pins with decoupling (PCB course Module 3.3).
# Topology after SAM D21 data sheet Figure 45-1 and Table 45-1 (notes 3 and 4);
# all values are the learner's exercise.
import sys
import schemdraw
import schemdraw.elements as elm

schemdraw.config(fontsize=13, margin=0.6)
with schemdraw.Drawing(file=sys.argv[1], show=False) as d:
    mcu = elm.Ic(pins=[
        elm.IcPin(name='VDDIN', anchorname='vddin', side='top', slot='1/4'),
        elm.IcPin(name='VDDIO', anchorname='vddio1', side='top', slot='2/4'),
        elm.IcPin(name='VDDIO', anchorname='vddio2', side='top', slot='3/4'),
        elm.IcPin(name='VDDANA', anchorname='vddana', side='top', slot='4/4'),
        elm.IcPin(name='VDDCORE', anchorname='vddcore', side='right', slot='1/1'),
        elm.IcPin(name='GND (all)', anchorname='gnd', side='bottom', slot='1/2'),
        elm.IcPin(name='GNDANA', anchorname='gndana', side='bottom', slot='2/2'),
    ], size=(14, 2.5), pinspacing=3.5).label('U2  ATSAMD21G18A', loc='center')

    rail_y = mcu.vddin.y + 5
    # supply in, optional inductor, bulk capacitor
    elm.Dot(open=True, radius=0.14).at((mcu.vddin.x - 9, rail_y)).label('3.3 V from\nregulator', loc='left')
    elm.Inductor2().right().label('L1 ?\n(note 3)', loc='top')
    bulk = elm.Dot()
    elm.Capacitor().down().label('C1 ?\nbulk', loc='bottom')
    elm.Ground()
    # one small capacitor beside each digital supply pin
    names = ['C2 ?', 'C3 ?', 'C4 ?']
    for pin, name in zip([mcu.vddin, mcu.vddio1, mcu.vddio2], names):
        elm.Dot().at((pin.x - 1.6, rail_y))
        elm.Capacitor().down().length(2.5).label(name, loc='bottom')
        elm.Ground()
        elm.Line().at((pin.x, rail_y)).to(pin)
        elm.Dot().at((pin.x, rail_y))
    elm.Line().at(bulk.center).to((mcu.vddio2.x, rail_y))
    # VDDANA through a ferrite bead, with its own capacitors
    elm.Inductor2().at((mcu.vddio2.x, rail_y)).to((mcu.vddana.x, rail_y)).label('FB1 ?\nferrite bead (note 4)', loc='top')
    ana = elm.Dot()
    elm.Line().right(1.6)
    elm.Dot()
    d.push()
    elm.Capacitor().down().length(2.5).label('C5 ?', loc='bottom')
    elm.Ground()
    d.pop()
    elm.Line().right(1.6)
    elm.Capacitor().down().length(2.5).label('C6 ?\nbulk', loc='bottom')
    elm.Ground()
    elm.Line().at(ana.center).to(mcu.vddana)
    # VDDCORE: the internal regulator output, a capacitor only
    elm.Line().at(mcu.vddcore).right(2)
    elm.Capacitor().down().label('C7 ?\nVDDCORE\nonly', loc='bottom')
    elm.Ground()
    elm.Line().at(mcu.gnd).down(0.8)
    elm.Ground()
    elm.Line().at(mcu.gndana).down(0.8)
    elm.Ground()
