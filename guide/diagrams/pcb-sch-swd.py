# 10-pin Cortex Debug Connector for SWD (PCB course Modules 4.1 and 12).
# Pin assignment from SAM D21 data sheet Figure 45-11 / Table 45-9;
# the pull-up value is the learner's exercise (Table 45-8 vs. Table 45-9).
import sys
import schemdraw
import schemdraw.elements as elm

schemdraw.config(fontsize=13, margin=0.6)
with schemdraw.Drawing(file=sys.argv[1], show=False) as d:
    j = elm.Ic(pins=[
        elm.IcPin(name='VTref', pin='1', anchorname='p1', side='left', slot='5/5'),
        elm.IcPin(name='GND', pin='3', anchorname='p3', side='left', slot='4/5'),
        elm.IcPin(name='GND', pin='5', anchorname='p5', side='left', slot='3/5'),
        elm.IcPin(name='NC', pin='7', anchorname='p7', side='left', slot='2/5'),
        elm.IcPin(name='NC', pin='9', anchorname='p9', side='left', slot='1/5'),
        elm.IcPin(name='SWDIO', pin='2', anchorname='p2', side='right', slot='5/5'),
        elm.IcPin(name='SWCLK', pin='4', anchorname='p4', side='right', slot='4/5'),
        elm.IcPin(name='NC', pin='6', anchorname='p6', side='right', slot='3/5'),
        elm.IcPin(name='NC', pin='8', anchorname='p8', side='right', slot='2/5'),
        elm.IcPin(name='nRESET', pin='10', anchorname='p10', side='right', slot='1/5'),
    ], size=(4, 6.5), pinspacing=1.2).label('J2  SWD header\n2 x 5, 1.27 mm', loc='top')

    elm.Line().at(j.p1).left(2)
    elm.Vdd().label('3.3 V')
    elm.Line().at(j.p3).left(1.5)
    g = elm.Dot()
    elm.Line().at(j.p5).left(1.5)
    elm.Line().to(g.center)
    elm.Line().at(g.center).left(1.5)
    elm.Ground()

    elm.Line().at(j.p2).right(6)
    elm.Dot(open=True, radius=0.14).label('PA31 / SWDIO', loc='right')
    elm.Line().at(j.p4).right(3)
    k = elm.Dot()
    elm.Line().right(3)
    elm.Dot(open=True, radius=0.14).label('PA30 / SWCLK', loc='right')
    elm.Line().at(k.center).up(2.2)
    elm.Resistor().up().label('R ?\npull-up', loc='bottom')
    elm.Vdd().label('3.3 V')
    elm.Line().at(j.p10).right(6)
    elm.Dot(open=True, radius=0.14).label('to reset circuit\n(through R3)', loc='right')
