# Button on a GPIO pin with the pin's internal pull-up (RTOS Module 9)
import sys
import schemdraw
import schemdraw.elements as elm

schemdraw.config(fontsize=13)
with schemdraw.Drawing(file=sys.argv[1], show=False) as d:
    vdd = elm.Vdd().label('3.3 V')
    res = elm.Resistor().down().label('internal pull-up\n(PINCFG.PULLEN)', loc='bottom')
    node = elm.Dot()
    d.push()
    inp = elm.Line().left(3).label('to input buffer', loc='top')
    d.pop()
    wire = elm.Line().right(2.5)
    elm.Dot(open=True, radius=0.14).label('pin', loc='top')
    elm.Line().right(2)
    elm.Button().down().label('button', loc='bottom')
    elm.Ground()
    elm.EncircleBox([vdd, res, node, inp, wire], padx=0.4, pady=0.4).linestyle('--').label('inside the SAMD21', loc='top')
    elm.Label().at((inp.end[0], inp.end[1] - 1.6)).label('released: pin reads 1\npressed: pin reads 0', halign='left')
