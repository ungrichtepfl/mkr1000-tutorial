# One UART byte on the wire, 8N1: the character 'A' (0x41 = 0100 0001),
# sent LSB first (bare-metal Appendix C.1). Time runs left to right,
# one slot per bit time.
import sys
import schemdraw
from schemdraw import logic

schemdraw.config(fontsize=13)
FIELDS = ['idle', 'start', 'b0', 'b1', 'b2', 'b3', 'b4', 'b5', 'b6', 'b7', 'stop', 'idle']
with schemdraw.Drawing(file=sys.argv[1], show=False) as d:
    logic.TimingDiagram(
        {'signal': [
            {'name': 'bit', 'wave': '=' * len(FIELDS), 'data': FIELDS},
            {'name': 'TX line', 'wave': '1010....101.'},
            {'name': 'value', 'wave': 'x.========x.', 'data': ['1', '0', '0', '0', '0', '0', '1', '0']},
        ]},
        ygap=0.5, risetime=0.1, yheight=0.8)
