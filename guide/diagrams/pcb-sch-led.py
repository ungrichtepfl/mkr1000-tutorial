# Two ways to drive an LED from a SAMD21 pin (PCB course Module 4.4).
# Left: directly from the pin. Right: through an N-channel MOSFET, as the
# MKR1000 does (sheet 1, Q6A/Q6B). Values are the learner's exercise.
import sys
import schemdraw
import schemdraw.elements as elm

schemdraw.config(fontsize=13, margin=0.6)
with schemdraw.Drawing(file=sys.argv[1], show=False) as d:
    # (a) direct drive
    elm.Dot(open=True, radius=0.14).label('GPIO pin\n(a) direct', loc='top')
    elm.Resistor().down().label('R1 ?', loc='bottom')
    elm.LED().down().label('D1', loc='bottom')
    elm.Ground()

    # (b) through a MOSFET
    elm.Vdd().at((10, 1)).label('3.3 V')
    elm.Resistor().down().label('R2 ?', loc='bottom')
    elm.LED().down().label('D2', loc='bottom')
    q = elm.NFet().anchor('drain').theta(0).reverse().label('Q1', loc='right')
    elm.Line().at(q.source).down(0.5)
    elm.Ground()
    elm.Line().at(q.gate).left(1.5)
    g = elm.Dot()
    elm.Line().left(1.5)
    elm.Dot(open=True, radius=0.14).label('GPIO pin\n(b) via MOSFET', loc='left')
    elm.Resistor().at(g.center).down().label('R3 ?', loc='bottom')
    elm.Ground()
