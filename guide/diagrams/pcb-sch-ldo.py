# 3.3 V linear regulator with its capacitors (PCB course Module 2.4 and 3.4).
# Values are the learner's exercise (regulator data sheet).
import sys
import schemdraw
import schemdraw.elements as elm

schemdraw.config(fontsize=13, margin=0.6)
with schemdraw.Drawing(file=sys.argv[1], show=False) as d:
    elm.Dot(open=True, radius=0.14).label('from power path\n(5 V or cell)', loc='left')
    elm.Line().right(2)
    cin = elm.Dot()
    elm.Line().right(1.5)
    reg = elm.VoltageRegulator().right().anchor('in').label('U3  3.3 V LDO', loc='top', ofst=0.3)
    elm.Line().at(reg.out).right(1.5)
    cout = elm.Dot()
    elm.Line().right(2)
    elm.Dot(open=True, radius=0.14).label('3.3 V rail', loc='right')
    elm.Capacitor().at(cin.center).down().label('CIN ?', loc='bottom')
    elm.Ground()
    elm.Capacitor().at(cout.center).down().label('COUT ?\n(type, ESR?)', loc='bottom')
    elm.Ground()
    elm.Line().at(reg.gnd).down(1)
    elm.Ground()
