# Reset circuit at the SAMD21 RESET pin (PCB course Module 4.2).
# Topology after SAM D21 data sheet Figure 45-4; values are the learner's exercise.
import sys
import schemdraw
import schemdraw.elements as elm

schemdraw.config(fontsize=13, margin=0.6)
with schemdraw.Drawing(file=sys.argv[1], show=False) as d:
    elm.Vdd().label('3.3 V')
    elm.Resistor().down().label('R1 ?\npull-up', loc="bottom")
    elm.Dot()
    d.push()
    elm.Line().right(3)
    elm.Dot()
    d.push()
    elm.Capacitor().down().label('C1 ?', loc="bottom")
    elm.Ground()
    d.pop()
    elm.Line().right(2.5)
    elm.Dot(open=True, radius=0.14).label('RESET pin (SAMD21)', loc='right')
    d.pop()
    d.push()
    elm.Line().left(3)
    elm.Resistor().down().label('R2 ?\nseries', loc='top')
    elm.Button().down().label('reset\nbutton', loc='top')
    elm.Ground()
    d.pop()
    elm.Resistor().down().label('R3 ?', loc="bottom")
    elm.Line().down(1)
    elm.Dot(open=True, radius=0.14).label('nRESET pin of SWD header', loc='right')
