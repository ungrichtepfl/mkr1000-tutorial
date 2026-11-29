# UART wiring between the MKR1000 and a USB-UART adapter (bare-metal Appendix C.1)
import sys
import schemdraw
import schemdraw.elements as elm

schemdraw.config(fontsize=13)
with schemdraw.Drawing(file=sys.argv[1], show=False) as d:
    mkr = elm.Ic(pins=[elm.IcPin(name='TX (D14)', anchorname='tx', side='right', slot='3/3'),
                       elm.IcPin(name='RX (D13)', anchorname='rx', side='right', slot='2/3'),
                       elm.IcPin(name='GND', anchorname='gnd', side='right', slot='1/3')],
                 edgepadH=0.6, pinspacing=1.1, w=3).label('MKR1000', loc='top', ofst=0.3)
    ada = elm.Ic(pins=[elm.IcPin(name='RX', anchorname='rx', side='left', slot='3/3'),
                       elm.IcPin(name='TX', anchorname='tx', side='left', slot='2/3'),
                       elm.IcPin(name='GND', anchorname='gnd', side='left', slot='1/3')],
                 edgepadH=0.6, pinspacing=1.1, w=2.6).label('USB-UART adapter', loc='top', ofst=0.3) \
        .at((mkr.tx[0] + 7, mkr.tx[1])).anchor('rx')
    elm.Wire('-', arrow='->').at(mkr.tx).to(ada.rx).label('data out', loc='top')
    elm.Wire('-', arrow='<-').at(mkr.rx).to(ada.tx).linestyle('--').label('optional: data in', loc='top')
    elm.Wire('-').at(mkr.gnd).to(ada.gnd).label('common GND', loc='top')
