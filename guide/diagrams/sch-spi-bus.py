# SPI: shared SCK/MOSI/MISO, one chip-select line per slave (bare-metal Appendix C.3)
import sys
import schemdraw
import schemdraw.elements as elm

schemdraw.config(fontsize=13)
PINS = [('SCK', 'sck'), ('MOSI', 'mosi'), ('MISO', 'miso'), ('CS', 'cs')]
with schemdraw.Drawing(file=sys.argv[1], show=False) as d:
    m = elm.Ic(pins=[elm.IcPin(name='SCK', anchorname='sck', side='right', slot='5/5'),
                     elm.IcPin(name='MOSI', anchorname='mosi', side='right', slot='4/5'),
                     elm.IcPin(name='MISO', anchorname='miso', side='right', slot='3/5'),
                     elm.IcPin(name='CS1', anchorname='cs1', side='right', slot='2/5'),
                     elm.IcPin(name='CS2', anchorname='cs2', side='right', slot='1/5')],
               edgepadH=0.5, pinspacing=1.0, w=2.6).theta(0).label('master (SAMD21)', loc='top', ofst=0.3)
    x0 = m.sck[0]
    s1 = elm.Ic(pins=[elm.IcPin(name=n, anchorname=a, side='left', slot=f'{4 - i}/4') for i, (n, a) in enumerate(PINS)],
                edgepadH=0.5, pinspacing=1.0, w=2.2).theta(0).label('slave 1', loc='right', ofst=0.3) \
        .at((x0 + 8, m.sck[1])).anchor('sck')
    s2 = elm.Ic(pins=[elm.IcPin(name=n, anchorname=a, side='left', slot=f'{4 - i}/4') for i, (n, a) in enumerate(PINS)],
                edgepadH=0.5, pinspacing=1.0, w=2.2).theta(0).label('slave 2', loc='right', ofst=0.3) \
        .at((x0 + 8, m.sck[1] - 5.5)).anchor('sck')
    # shared bus lines: master pin -> vertical bus -> both slaves
    for k, sig in enumerate(('sck', 'mosi', 'miso')):
        bx = x0 + 1.5 + 1.2 * k
        mp, p1, p2 = getattr(m, sig), getattr(s1, sig), getattr(s2, sig)
        arrow = '<-' if sig == 'miso' else '->'
        elm.Line().at(mp).to((bx, mp[1]))
        elm.Line().at((bx, mp[1])).to((bx, p2[1]))
        elm.Line(arrow=arrow).at((bx, p1[1])).to(p1)
        elm.Line(arrow=arrow).at((bx, p2[1])).to(p2)
        elm.Dot().at((bx, p1[1]))
    # one chip select per slave
    cx1, cx2 = x0 + 5.6, x0 + 6.3
    elm.Line().at(m.cs1).to((cx1, m.cs1[1]))
    elm.Line().at((cx1, m.cs1[1])).to((cx1, s1.cs[1]))
    elm.Line(arrow='->').at((cx1, s1.cs[1])).to(s1.cs)
    elm.Line().at(m.cs2).to((cx2, m.cs2[1]))
    elm.Line().at((cx2, m.cs2[1])).to((cx2, s2.cs[1]))
    elm.Line(arrow='->').at((cx2, s2.cs[1])).to(s2.cs)
    elm.Label().at((x0 + 0.4, s2.cs[1] - 1.2)).label('SCK, MOSI, MISO shared; one CS per slave (low = selected)', halign='left')
