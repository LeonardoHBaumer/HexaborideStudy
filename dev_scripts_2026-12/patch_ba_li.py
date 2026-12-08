
import pathlib
p = pathlib.Path.home()/"HexaborideStudy/materials/HexaborideMaterials.cc"
s = p.read_text()
reps = [
 ('fBaB6_Li1 = new G4Material("BaB6_Li1", 4.272*g/cm3, 3);', 'fBaB6_Li1 = new G4Material("BaB6_Li1", 4.2904*g/cm3, 3);'),
 ('fBaB6_Li25 = new G4Material("BaB6_Li25", 4.288*g/cm3, 3);', 'fBaB6_Li25 = new G4Material("BaB6_Li25", 4.3064*g/cm3, 3);'),
 ('  // BaB6_Li1: M = 137.327 + 64.866 + 0.491 = 202.684 g/mol\n', '  // BaB6_Li1: M = 137.327 + 64.866 + 0.491 = 202.684 g/mol; rho = 4.28 x 202.684 / 202.193 = 4.2904 (constant cell volume)\n'),
 ('  // BaB6_Li25: M = 137.327 + 64.866 + 1.245 = 203.438 g/mol\n', '  // BaB6_Li25: M = 137.327 + 64.866 + 1.245 = 203.438 g/mol; rho = 4.28 x 203.438 / 202.193 = 4.3064 (constant cell volume)\n'),
]
for o,n in reps:
    assert s.count(o)==1, o[:50]
    s = s.replace(o,n)
p.write_text(s); print("ok")
