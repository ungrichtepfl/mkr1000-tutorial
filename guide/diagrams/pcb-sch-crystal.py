# 32.768 kHz crystal with load capacitors (PCB course Module 4.3).
# After SAM D21 data sheet Figure 45-9; CLEXT is the learner's exercise.
import sys
import schemdraw
import schemdraw.elements as elm

schemdraw.config(fontsize=13, margin=0.6)
with schemdraw.Drawing(file=sys.argv[1], show=False) as d:
    elm.Dot(open=True, radius=0.14).label('XIN32\n(PA00)', loc='left')
    elm.Line().right(1.5)
    left = elm.Dot()
    elm.Crystal().right().label('Y1  32.768 kHz, CL = ? pF', loc='top')
    right = elm.Dot()
    elm.Line().right(1.5)
    elm.Dot(open=True, radius=0.14).label('XOUT32\n(PA01)', loc='right')
    elm.Capacitor().at(left.center).down().label('C1\nCLEXT ?', loc='bottom')
    elm.Ground()
    elm.Capacitor().at(right.center).down().label('C2\nCLEXT ?', loc='bottom')
    elm.Ground()
