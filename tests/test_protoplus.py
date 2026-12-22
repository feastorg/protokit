"""protoplus's node grid, as #48 accepted it. protoplus.kicad_dru ignores clearance
between two pads of the node footprint, so DRC would pass a node moved close to its
neighbour without touching it (0.2 mm left leaves 0.078 mm between ring and strip):
this test holds every node to the 2.54 mm grid instead."""

import re
import unittest
from pathlib import Path

BOARD = Path(__file__).resolve().parent.parent / "boards" / "protoplus" / "protoplus.kicad_pcb"
NODE = "KMLib_Proto:OrthogonalBus_Node_ProtoPlus"
NODES = 118
PITCH = 2.54
ORIGIN = (149.82, 88.78)  # the bottom row's first node
# Row 0 was drawn 5 um off the grid (y 55.765, x from 149.815). Snapping it would move
# copper and mask by 5 um for nothing; 0.01 mm is far under the footprint's 0.1 mm gaps.
TOLERANCE = 0.01


def nodes(text: str) -> list[tuple[str, ...]]:
    """Each node's `(at x y [angle])`, as strings."""
    return re.findall(r'\n\t\(footprint "' + re.escape(NODE) + r'"\n(?:\t\t.*\n)*?\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',
                      text)


class ProtoplusTest(unittest.TestCase):
    def setUp(self):
        self.nodes = nodes(BOARD.read_text())

    def test_every_node_is_on_the_grid_unrotated(self):
        self.assertEqual(len(self.nodes), NODES)
        cells = set()
        for x, y, angle in self.nodes:
            self.assertIn(angle, ("", "0"), f"node at ({x}, {y}) is rotated")
            cell = []
            for v, o in ((float(x), ORIGIN[0]), (float(y), ORIGIN[1])):
                n = round((v - o) / PITCH)
                self.assertLessEqual(abs(v - o - n * PITCH), TOLERANCE, f"node at ({x}, {y}) is off the grid")
                cell.append(n)
            cells.add(tuple(cell))
        self.assertEqual(len(cells), NODES, "two nodes share a grid point")


if __name__ == "__main__":
    unittest.main()
