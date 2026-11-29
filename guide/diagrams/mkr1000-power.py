# MKR1000 power path, simplified (source: ABX00004 schematic, sheet 2).
# Values and the LDO part number are left out on purpose: finding them in
# the real schematic is an exercise in the bare-metal course (Module 0.4).
# Q2 and Q5 are each two P-MOSFETs back to back; one symbol stands for the
# pair, and their gate drive (Q1, Q4, resistors) is not drawn.
import sys
import schemdraw
import schemdraw.elements as elm

schemdraw.config(fontsize=13)
RAIL = 0.0      # +5 V / battery / LDO line
CTRL = 3.0      # control line from +5 V above the rail
with schemdraw.Drawing(file=sys.argv[1], show=False) as d:
    # Inputs, each through its switch (source to the input, drain to +5 V)
    for y, name, ref in [(RAIL, 'VUSB', 'Q2'), (RAIL - 2.6, 'VIN', 'Q5')]:
        elm.Dot(open=True, radius=0.14).at((0, y)).label(name, loc='left')
        elm.Line().at((0, y)).to((0.8, y))
        q = elm.PFet().theta(90).at((0.8, y)).anchor('source').label(ref, loc='top', ofst=0.1)
        elm.Line().at(q.drain).to((4.0, y))
    elm.Line().at((4.0, RAIL - 2.6)).to((4.0, RAIL))
    n5 = elm.Dot().at((4.0, RAIL)).label('+5 V\n(5V pin)', loc='bottom', ofst=0.15)
    elm.Label().at((0.2, RAIL - 4.3)).label('Q2, Q5: two P-MOSFETs each;\ngate drive not drawn', halign='left')

    # Charge LED from +5 V to STAT, then the charger
    elm.Line().at(n5.center).to((6.0, RAIL))
    tap = elm.Dot()
    elm.Resistor().down(1.5).at(tap.center).label('R5', loc='bottom')
    elm.LED().down(1.5).label('DL2\norange', loc='bottom')
    led_end = (6.0, RAIL - 3.0)
    chg = elm.Ic(pins=[elm.IcPin(name='VDD', anchorname='vdd', side='left', slot='2/2'),
                       elm.IcPin(name='STAT', anchorname='stat', side='left', slot='1/2'),
                       elm.IcPin(name='VBAT', anchorname='vbat', side='right', slot='2/2'),
                       elm.IcPin(name='PROG', anchorname='prog', side='right', slot='1/2')],
                 pinspacing=3.0, w=3.0, edgepadH=0.5).theta(0) \
        .label('U1 MCP73830\ncharger', loc='top', ofst=0.2).at((8.0, RAIL)).anchor('vdd')
    elm.Line().at(tap.center).to(chg.vdd)
    elm.Line().at(led_end).to((led_end[0], chg.stat[1]))
    elm.Line().at((led_end[0], chg.stat[1])).to(chg.stat)
    elm.Line().at(chg.prog).right(0.8)
    elm.Resistor().down(1.4).label('R3', loc='bottom')
    elm.Ground()

    # Battery: PTC fuse to the LiPo plug
    xb = chg.vbat[0] + 3.0
    elm.Line().at(chg.vbat).to((xb, RAIL))
    nb = elm.Dot().at((xb, RAIL))
    elm.Fuse().down(1.8).at(nb.center).label('F1 (PTC)', loc='bottom')
    elm.Battery().down(1.6).reverse().label('J2: LiPo cell', loc='bottom')
    elm.Ground()

    # Battery into the LDO through Q3A (drain to battery, source to LDO)
    elm.Line().at(nb.center).to((xb + 2.2, RAIL))
    q3a = elm.PFet().theta(90).flip().at((xb + 2.2, RAIL)).anchor('drain') \
        .label('Q3A', loc='bottom', ofst=0.1)
    xl = q3a.source[0] + 1.2
    elm.Line().at(q3a.source).to((xl, RAIL))
    nl = elm.Dot().at((xl, RAIL))
    ldo = elm.Ic(pins=[elm.IcPin(name='IN', anchorname='vin', side='left'),
                       elm.IcPin(name='OUT', anchorname='vout', side='right'),
                       elm.IcPin(name='GND', anchorname='gnd', side='bottom')],
                 w=2.2, h=1.6).theta(0).label('U2 3.3 V LDO', loc='top', ofst=0.2) \
        .at((xl + 1.0, RAIL)).anchor('vin')
    elm.Line().at(nl.center).to(ldo.vin)
    elm.Ground().at(ldo.gnd)
    elm.Line().at(ldo.vout).right(1.0)
    elm.Dot(open=True, radius=0.14).label('+3V3', loc='right')

    # Control line from +5 V: Q3A gate (off while 5 V is present, R10 pulls
    # it low when 5 V is gone) and the Schottky Q3B from +5 V to the LDO input
    elm.Line().at(n5.center).to((4.0, CTRL))
    elm.Line().to((xl, CTRL))
    elm.Schottky().at((xl, CTRL)).to(nl.center).label('Q3B', loc='bottom', ofst=0.1)
    elm.Line().at(q3a.gate).to((q3a.gate[0], CTRL))
    elm.Dot().at((q3a.gate[0], CTRL))
    xr = q3a.gate[0] - 1.3
    elm.Dot().at((xr, CTRL))
    elm.Resistor().down(1.6).at((xr, CTRL)).label('R10', loc='bottom')
    elm.Ground()
