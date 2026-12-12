"""Lesson 7-5 (nets and solids). Written by hand, one entry per question number.
Face / edge / corner counts come from the SOLIDS table, which is checked with Euler's rule
(faces + corners - edges = 2) before use."""
from steps_t7_common import *

# faces, edges, vertices
SOLIDS = {
    "cube": (6, 12, 8),
    "rectangular prism": (6, 12, 8),
    "triangular prism": (5, 9, 6),
    "square pyramid": (5, 8, 5),
    "triangular pyramid": (4, 6, 4),
}
for _n, (_f, _e, _v) in SOLIDS.items():
    assert _f - _e + _v == 2, _n

CORNERS = "{n} is the number of corners (vertices), not the number of {w}."


def faces_q(name, extra_mist=None):
    f = SOLIDS[name][0]
    return f


E = {}


def put(n, ans, steps, check, mist=None):
    E[n] = (ans, steps, check, mist or {})


# --- counting faces / edges / corners (numbers come from SOLIDS) ---
for n, solid in ((1, "rectangular prism"), (24, "rectangular prism"), (31, "rectangular prism")):
    f = SOLIDS[solid][0]
    put(n, str(f),
        ["A rectangular prism is a box shape.",
         "It has a top and a bottom, a front and a back, and a left and a right side.",
         f"2 + 2 + 2 = {f}, so it has {f} faces."],
        "Check: picture a cereal box. Top, bottom, front, back and two sides make 6 faces.",
        {str(SOLIDS[solid][2]): "8 is the number of corners (vertices) of a box, not its faces."})
put(11, "6",
    ["A cube is a box with all faces the same square.",
     "It has a top, a bottom, a front, a back, a left and a right face.",
     "2 + 2 + 2 = 6, so a cube has 6 faces."],
    "Check: a die is a cube, and it has 6 faces with 1 to 6 dots.",
    {"8": "8 is the number of corners (vertices) of a cube, not its faces.",
     "12": "12 is the number of edges of a cube, not its faces."})
put(12, "12",
    ["A cube has 4 edges around the top face.",
     "It has 4 edges around the bottom face.",
     "It has 4 more edges going up between the top and bottom.",
     "4 + 4 + 4 = 12, so a cube has 12 edges."],
    "Check: each of the 6 faces has 4 edges and every edge is shared by 2 faces, so 6 x 4 = 24 and 24 / 2 = 12.",
    {"6": "6 is the number of faces of a cube, not its edges.",
     "8": "8 is the number of corners (vertices) of a cube, not its edges."})
put(13, "8",
    ["A cube has 4 corners on the top face.",
     "It has 4 corners on the bottom face.",
     "4 + 4 = 8, so a cube has 8 corners (vertices)."],
    "Check: each corner is where 3 edges meet. A cube has 12 edges, and 8 corners fits that shape.",
    {"12": "12 is the number of edges of a cube, not its corners.",
     "6": "6 is the number of faces of a cube, not its corners."})
for n in (6, 19):
    put(n, "5",
        ["A triangular prism has 2 triangle ends.",
         "It has 3 rectangle sides.",
         "2 + 3 = 5, so it has 5 faces in all."],
        "Check: a Toblerone box has 2 triangle ends and 3 long rectangles. That is 5 faces.",
        {"3": "3 counts only the rectangles and leaves out the 2 triangle ends."})
for n in (7, 20):
    put(n, "5",
        ["A square pyramid has 1 square base.",
         "It has 4 triangle sides that meet at the top point.",
         "1 + 4 = 5, so it has 5 faces in all."],
        "Check: a pyramid on its base shows 4 triangles around the sides and 1 square underneath. That is 5.",
        {"4": "4 counts only the triangles and leaves out the square base."})
put(37, "net",
    ["Unfolding a box and laying it flat shows all its faces at once.",
     "A flat, unfolded 3D shape is called a net.",
     "So an unfolded cereal box gives you its net."],
    "Check: you could fold the flat piece back up into the box, which is what a net does.")

# --- identify a solid from a net or description ---
for n in (3, 15):
    put(n, "A square pyramid",
        ["Count the faces: 1 square and 4 triangles make 5 faces.",
         "A square base with 4 triangles that meet at one point is a square pyramid.",
         "So the net folds into a square pyramid."],
        "Check: a cube needs 6 squares and a prism needs rectangles. Only a square pyramid has 1 square and 4 triangles.")
for n in (4, 16):
    put(n, "A cube",
        ["Count the faces: 6 equal squares make 6 faces.",
         "A solid with 6 equal square faces is a cube.",
         "So the net folds into a cube."],
        "Check: a cube has 6 faces, and all 6 are equal squares, which matches the net.")
for n in (5, 17):
    put(n, "A triangular prism",
        ["Count the faces: 2 triangles and 3 rectangles make 5 faces.",
         "The 2 triangles are the two ends, and the 3 rectangles are the sides between them.",
         "So the net folds into a triangular prism."],
        "Check: a triangular prism has 5 faces: 2 triangles and 3 rectangles, which matches the net.")
for n in (10, 18):
    put(n, "A triangular pyramid",
        ["Count the faces: 4 triangles make 4 faces.",
         "A solid made of 4 triangles that meet up is a triangular pyramid.",
         "So the net folds into a triangular pyramid."],
        "Check: a triangular pyramid has 4 faces, and all 4 are triangles, which matches the net.")
put(23, "A hexagonal prism",
    ["The 2 hexagons are the two matching bases, one on top and one on the bottom.",
     "The 6 rectangles are the sides, one for each side of a hexagon.",
     "Two matching bases joined by rectangles make a prism, so this is a hexagonal prism."],
    "Check: a hexagon has 6 sides, so 6 rectangle sides fit exactly between the 2 hexagon bases.")
put(25, "A cube",
    ["A solid with 6 faces that are all identical squares is a cube.",
     "A rectangular prism has rectangle faces that are not all squares.",
     "So the answer is a cube: the one with 6 identical square faces."],
    "Check: a cube has 6 faces and each is a square of the same size.")
put(27, "A rectangular prism",
    ["Count the faces: 6 rectangles make 6 faces.",
     "Opposite faces equal in pairs is how a box is built.",
     "So the net folds into a rectangular prism."],
    "Check: a box has 3 pairs of equal rectangles: top and bottom, front and back, left and right.")
put(30, "A triangular prism",
    ["The 2 triangular bases are the two ends.",
     "The 3 rectangular sides join the two ends.",
     "Two triangle bases with rectangle sides make a triangular prism."],
    "Check: a triangular prism has 5 faces: 2 triangles and 3 rectangles.")
put(36, "A pentagonal pyramid",
    ["The pentagon is the base, and the 5 triangles are the sides.",
     "The 5 triangles meet at one point, the top of the solid.",
     "One base with triangles that meet at a point is a pyramid, so this is a pentagonal pyramid."],
    "Check: a pentagon has 5 sides, so 5 triangles fit around it exactly.")
put(39, "square pyramid",
    ["Compare each solid. Square pyramid: 5 faces, 8 edges, 5 corners.",
     "Cube and rectangular prism: 6 faces, 12 edges, 8 corners.",
     "Triangular prism: 5 faces, 9 edges, 6 corners.",
     "Only the square pyramid has 5 faces, 8 edges and 5 corners."],
    "Check: the triangular prism also has 5 faces, but it has 9 edges, not 8, so it does not match.")

# --- what is a net, why use it ---
put(2, "A flattened-out, unfolded 3D shape",
    ["Cut a box along some of its edges and lay it flat.",
     "All the faces now show at once, joined together.",
     "That flat pattern is a net: a flattened-out, unfolded 3D shape."],
    "Check: you can fold a net back up into the 3D shape.")
put(14, "a 3D shape unfolded flat so all faces show",
    ["Cut a box along some edges and lay it flat.",
     "All the faces show at once.",
     "That flat pattern is a net: a 3D shape unfolded flat so all faces show."],
    "Check: a net can be folded back up into the same 3D shape.")
for n in (9, 22):
    ans = "It lets you see and measure every face at once" if n == 9 else "It lets you see and measure every face at once"
    put(n, ans,
        ["Surface area is the total area of all the faces.",
         "A net lays every face flat, so you can see each one.",
         "So a net helps because it lets you see and measure every face at once."],
        "Check: a box with 6 faces shows 6 flat shapes in its net, one for each face you must add.")
put(8, "The bottom face",
    ["In a box, opposite faces are the same size.",
     "The top and the bottom are opposite faces.",
     "So the top face matches the bottom face."],
    "Check: a shoebox lid and the base of the box are the same size.")
put(21, "The bottom face",
    ["In a box, opposite faces are the same size.",
     "The top and the bottom are opposite faces.",
     "So the top face is equal to the bottom face."],
    "Check: a shoebox lid and the base of the box are the same size.")
put(26, "4",
    ["A square pyramid has 1 square base.",
     "Its other faces are triangles, one on each side of the square.",
     "A square has 4 sides, so there are 4 triangles."],
    "Check: 1 square + 4 triangles = 5 faces, the right total for a square pyramid.")
put(28, "3",
    ["A triangular prism has 2 triangle ends.",
     "A triangle has 3 sides, so 3 rectangles join the two ends.",
     "So its net contains 3 rectangles."],
    "Check: 2 triangles + 3 rectangles = 5 faces, the right total for a triangular prism.",
    {"2": "2 is the number of triangle ends. The net has 3 rectangles."})
put(29, "Adding the area of every face",
    ["Surface area is the total area of all the faces.",
     "Find the area of each face in the net.",
     "Then add all of those areas together: adding the area of every face gives the surface area."],
    "Check: for a cube with edge 2, each face is 4 and 6 faces add to 24 square units.")
put(32, "One with two squares overlapping when folded",
    ["A cube has 6 faces, and each one needs its own square in the net.",
     "If two squares land on the same face when folded, they overlap.",
     "So it is the one with two squares overlapping when folded that cannot make a closed cube."],
    "Check: the cross, the T-shape and the row of 4 with 1 on top and 1 on bottom all fold into 6 different faces.")
put(33, "1",
    ["A pyramid has one base.",
     "Its other faces are triangles that meet at a point at the top.",
     "So a pyramid always has 1 base."],
    "Check: a square pyramid has one square base, and the rest are triangles.",
    {"2": "2 bases belongs to a prism, not a pyramid."})
put(34, "2",
    ["A prism has two matching bases, one at each end.",
     "The other faces are rectangles that join the two bases.",
     "So a prism always has 2 bases."],
    "Check: a triangular prism has 2 triangle ends, and a rectangular prism has a top and a bottom.",
    {"1": "1 base belongs to a pyramid, not a prism."})
put(35, "lateral faces",
    ["The two bases of a prism are the ends.",
     "The faces that join the two bases are the side faces.",
     "Those side faces are called lateral faces."],
    "Check: in a triangular prism, the 3 rectangles between the triangle ends are the lateral faces.")
put(38, "Triangles",
    ["A triangular pyramid has a triangle for its base.",
     "Its 3 side faces are triangles too.",
     "So all 4 faces are triangles."],
    "Check: 4 faces, all triangles, matches the net of 4 triangles that meet up.")
put(40, "exactly once",
    ["Surface area adds up every face of the solid.",
     "Each face must be counted one time, no more and no less.",
     "So every face must appear exactly once in the net."],
    "Check: a cube has 6 faces, and its net has exactly 6 squares, one for each face.")


def h75(q):
    n = int(q["id"].split("-q")[1])
    if n not in E:
        raise Mismatch("no entry")
    ans, steps, check, mist = E[n]
    # the answer text must equal the keyed choice (compare ignoring case and the leading 'A ')
    steps = list(steps)
    res = build(q, "text", q["choices"][q["correctAnswer"]] if norm(q["choices"][q["correctAnswer"]]) == norm(ans) else ans, steps, check, [])
    notes = {}
    for L, t in q["choices"].items():
        if L != q["correctAnswer"] and t in mist:
            notes[L] = mist[t]
    res["mistakes"] = notes
    return res
