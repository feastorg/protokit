"""protoplus's node grid, as #48 accepted it. protoplus.kicad_dru ignores clearance
between two pads of the node footprint, so DRC would pass a node moved close to its
neighbour without touching it (0.2 mm left leaves 0.028 mm between ring and strip):
this test holds every node to its point on the 2.54 mm grid instead."""

import re
import unittest
from pathlib import Path

BOARD = Path(__file__).resolve().parent.parent / "boards" / "protoplus" / "protoplus.kicad_pcb"
NODE = "KMLib_Proto:OrthogonalBus_Node_ProtoPlus"
PITCH = 2.54
ORIGIN = (144.74, 55.76)  # the grid point of row 0, column 0, which has no node
ROWS, COLS = 14, 9
# Every grid point but columns 0, 1, 7 and 8 of the first and last rows: 118 nodes.
CELLS = {(r, c) for r in range(ROWS) for c in range(COLS)
         if r not in (0, ROWS - 1) or 2 <= c <= COLS - 3}
# Row 0 was drawn 5 um off the grid (y 55.765, x from 149.815). Snapping it would move
# copper and mask by 5 um for nothing; 0.01 mm is far under the footprint's 0.15 mm gaps.
TOLERANCE = 0.01


def nodes(text: str) -> list[tuple[str, ...]]:
    """Each node's layer and `(at x y [angle])`, as strings."""
    return re.findall(r'\n\s*\(footprint "' + re.escape(NODE) + r'"\n\s*\(layer "([^"]+)"\)\n(?:\s*\(uuid .*\)\n)?'
                      r'\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', text)


class ProtoplusTest(unittest.TestCase):
    def setUp(self):
        self.nodes = nodes(BOARD.read_text())

    def test_every_node_is_on_its_grid_point_front_unrotated(self):
        self.assertEqual(BOARD.read_text().count(f'(footprint "{NODE}"'), len(self.nodes))
        cells = []
        for layer, x, y, angle in self.nodes:
            self.assertEqual(layer, "F.Cu", f"node at ({x}, {y}) is on {layer}")
            self.assertIn(angle, ("", "0"), f"node at ({x}, {y}) is rotated")
            cell = []
            for v, o in ((float(y), ORIGIN[1]), (float(x), ORIGIN[0])):
                n = round((v - o) / PITCH)
                self.assertLessEqual(abs(v - o - n * PITCH), TOLERANCE, f"node at ({x}, {y}) is off the grid")
                cell.append(n)
            cells.append(tuple(cell))
        self.assertEqual(len(cells), len(set(cells)), "two nodes share a grid point")
        self.assertEqual(set(cells), CELLS)


if __name__ == "__main__":
    unittest.main()
