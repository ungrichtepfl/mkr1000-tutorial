# LiPo charger MCP73830 (PCB course Module 2.5). Pin names and numbers from
# the MCP73830/L data sheet (DS20005049E); values are the learner's exercise.
import sys
import schemdraw
import schemdraw.elements as elm

schemdraw.config(fontsize=13, margin=0.6)
with schemdraw.Drawing(file=sys.argv[1], show=False) as d:
    u = elm.Ic(pins=[
        elm.IcPin(name='VDD', pin='4', anchorname='vdd', side='left', slot='2/2'),
        elm.IcPin(name='STAT', pin='2', anchorname='stat', side='left', slot='1/2'),
        elm.IcPin(name='VBAT', pin='3', anchorname='vbat', side='right', slot='2/2'),
        elm.IcPin(name='PROG', pin='6', anchorname='prog', side='right', slot='1/2'),
        elm.IcPin(name='CE', pin='5', anchorname='ce', side='bottom', slot='1/2'),
        elm.IcPin(name='VSS, EP', pin='1, 7', anchorname='vss', side='bottom', slot='2/2'),
    ], size=(5, 4), pinspacing=2.5).label('U4  MCP73830', loc='top')

    elm.Line().at(u.vdd).left(5)
    cin = elm.Dot()
    elm.Line().left(1.5)
    elm.Dot(open=True, radius=0.14).label('5 V node', loc='left')
    elm.Capacitor().at(cin.center).down().label('CIN ?', loc='bottom')
    elm.Ground()
    # STAT sinks the LED current while charging
    elm.Line().at(u.stat).left(2.5)
    elm.LED().down().reverse().label('charge\nLED', loc='bottom')
    elm.Resistor().down().label('R ?', loc='bottom')
    elm.Dot(open=True, radius=0.14).label('LED supply ?', loc='bottom')

    elm.Line().at(u.vbat).right(3.5)
    cout = elm.Dot()
    elm.Line().right(1.5)
    elm.Dot(open=True, radius=0.14).label('to cell\n(via protection)', loc='right')
    elm.Capacitor().at(cout.center).down().label('COUT ?', loc='bottom')
    elm.Ground()
    elm.Line().at(u.prog).right(1.2)
    elm.Resistor().down().label('RPROG ?', loc='bottom')
    elm.Ground()

    elm.Line().at(u.ce).down(1)
    elm.Dot(open=True, radius=0.14).label('CE: to ?', loc='bottom')
    elm.Line().at(u.vss).down(1)
    elm.Ground()
