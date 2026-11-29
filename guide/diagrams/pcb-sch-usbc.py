# USB-C receptacle as a USB 2.0 device (PCB course Modules 2.2 and 4.5).
# Rd = 5.1 kOhm from Microchip AN1914 Table 1; ESD array and shield RC values
# are the learner's choice (SAM D21 data sheet Figure 45-15).
import sys
import schemdraw
import schemdraw.elements as elm

schemdraw.config(fontsize=13, margin=0.6)
with schemdraw.Drawing(file=sys.argv[1], show=False) as d:
    j = elm.Ic(pins=[
        elm.IcPin(name='VBUS (A4,A9,B4,B9)', anchorname='vbus', side='right', slot='3/3'),
        elm.IcPin(name='D+ (A6, B6)', anchorname='dp', side='right', slot='2/3'),
        elm.IcPin(name='D- (A7, B7)', anchorname='dm', side='right', slot='1/3'),
        elm.IcPin(name='CC1 (A5)', anchorname='cc1', side='left', slot='2/2'),
        elm.IcPin(name='CC2 (B5)', anchorname='cc2', side='left', slot='1/2'),
        elm.IcPin(name='GND', anchorname='gnd', side='bottom', slot='1/2'),
        elm.IcPin(name='SHIELD', anchorname='shield', side='bottom', slot='2/2'),
    ], size=(5, 4.5), pinspacing=1.4).label('J1  USB-C receptacle', loc='top')

    # CC pull-downs
    elm.Line().at(j.cc1).left(3.5)
    elm.Resistor().down().label('Rd1\n5.1 k', loc='bottom')
    elm.Ground()
    elm.Line().at(j.cc2).left(1.5)
    elm.Resistor().down().label('Rd2\n5.1 k', loc='bottom')
    elm.Ground()

    # VBUS to the power path
    elm.Line().at(j.vbus).right(8)
    elm.Dot(open=True, radius=0.14).label('VBUS to power path', loc='right')

    # data pair, with the ESD array below
    elm.Line().at(j.dm).right(2.5)
    dm = elm.Dot()
    elm.Line().right(5.5)
    elm.Dot(open=True, radius=0.14).label('USB D- (PA24)', loc='right')
    esd = elm.Ic(pins=[elm.IcPin(name='IO1', anchorname='io1', side='top', slot='1/2'),
                       elm.IcPin(name='IO2', anchorname='io2', side='top', slot='2/2'),
                       elm.IcPin(name='GND', anchorname='gnd', side='bottom', slot='1/1')],
                 size=(2.5, 1.5)).anchor('io1').at((dm.center.x, dm.center.y - 2.5)).label(
                     'U1  ESD array', loc='right', ofst=0.3)
    elm.Line().at(esd.io1).to(dm.center)
    elm.Line().at(j.dp).to((esd.io2.x, j.dp.y))
    dp = elm.Dot()
    elm.Line().right(8 - (esd.io2.x - j.dm.x) + 0.0)
    elm.Dot(open=True, radius=0.14).label('USB D+ (PA25)', loc='right')
    elm.Line().at(esd.io2).to(dp.center)
    elm.Ground().at(esd.gnd)

    elm.Line().at(j.gnd).down(1)
    elm.Ground()
    # shield through an RC to ground
    elm.Line().at(j.shield).down(1)
    sh = elm.Dot()
    elm.Resistor().down().label('R ?', loc='bottom')
    elm.Ground()
    elm.Line().at(sh.center).right(2)
    elm.Capacitor().down().label('C ?', loc='bottom')
    elm.Ground()
