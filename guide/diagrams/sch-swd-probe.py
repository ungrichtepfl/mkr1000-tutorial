# Raspberry Pi Pico with debugprobe firmware wired to the MKR1000 (bare-metal 12.7)
import sys
import schemdraw
import schemdraw.elements as elm

schemdraw.config(fontsize=13)
with schemdraw.Drawing(file=sys.argv[1], show=False) as d:
    pico = elm.Ic(pins=[elm.IcPin(name='GP2', anchorname='clk', side='right', slot='5/5'),
                        elm.IcPin(name='GP3', anchorname='dio', side='right', slot='4/5'),
                        elm.IcPin(name='GND', anchorname='gnd', side='right', slot='3/5'),
                        elm.IcPin(name='GP4 (UART TX)', anchorname='tx', side='right', slot='2/5'),
                        elm.IcPin(name='GP5 (UART RX)', anchorname='rx', side='right', slot='1/5')],
                  edgepadH=0.6, pinspacing=1.1, w=4.2).label('Pico with\ndebugprobe', loc='top', ofst=0.3)
    d += pico
    mkr = elm.Ic(pins=[elm.IcPin(name='SWCLK', anchorname='clk', side='left', slot='5/5'),
                       elm.IcPin(name='SWDIO', anchorname='dio', side='left', slot='4/5'),
                       elm.IcPin(name='GND', anchorname='gnd', side='left', slot='3/5'),
                       elm.IcPin(name='D13 (RX)', anchorname='rx', side='left', slot='2/5'),
                       elm.IcPin(name='D14 (TX)', anchorname='tx', side='left', slot='1/5')],
                 edgepadH=0.6, pinspacing=1.1, w=3.4).label('MKR1000\n(SWD pads +\nheader)', loc='top', ofst=0.3)
    d += mkr.at((pico.clk[0] + 6, pico.clk[1])).anchor('clk')
    elm.Wire('-').at(pico.clk).to(mkr.clk).label('SWCLK', loc='top')
    elm.Wire('-').at(pico.dio).to(mkr.dio).label('SWDIO', loc='top')
    elm.Wire('-').at(pico.gnd).to(mkr.gnd).label('GND', loc='top')
    elm.Wire('-', arrow='->').at(pico.tx).to(mkr.rx).linestyle('--')
    elm.Wire('-', arrow='<-').at(pico.rx).to(mkr.tx).linestyle('--').label('optional UART (crossed)', loc='bottom')
