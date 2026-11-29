# UART wiring between a Raspberry Pi header and the MKR1000 (Linux course Module 4)
import sys
import schemdraw
import schemdraw.elements as elm

schemdraw.config(fontsize=13)
with schemdraw.Drawing(file=sys.argv[1], show=False) as d:
    pi = elm.Ic(pins=[elm.IcPin(name='pin 8: GPIO14 (TXD)', anchorname='tx', side='right', slot='3/3'),
                      elm.IcPin(name='pin 10: GPIO15 (RXD)', anchorname='rx', side='right', slot='2/3'),
                      elm.IcPin(name='pin 6: GND', anchorname='gnd', side='right', slot='1/3')],
                edgepadH=0.6, pinspacing=1.1, w=5).label('Raspberry Pi header', loc='top', ofst=0.3)
    mkr = elm.Ic(pins=[elm.IcPin(name='D13 (PB23, RX)', anchorname='rx', side='left', slot='3/3'),
                       elm.IcPin(name='D14 (PB22, TX)', anchorname='tx', side='left', slot='2/3'),
                       elm.IcPin(name='GND', anchorname='gnd', side='left', slot='1/3')],
                 edgepadH=0.6, pinspacing=1.1, w=4).label('MKR1000', loc='top', ofst=0.3) \
        .at((pi.tx[0] + 6, pi.tx[1])).anchor('rx')
    elm.Wire('-', arrow='->').at(pi.tx).to(mkr.rx)
    elm.Wire('-', arrow='<-').at(pi.rx).to(mkr.tx)
    elm.Wire('-').at(pi.gnd).to(mkr.gnd).label('common GND', loc='top')
