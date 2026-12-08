
import pathlib, re
p = pathlib.Path.home()/"HexaborideStudy/materials/HexaborideMaterials.cc"
s = p.read_text()
mB, mB10 = 10.811, 10.013
met = {"Ca":("elCa",40.078,2.44), "Sr":("elSr",87.620,3.42), "Ba":("elBa",137.327,4.28)}
LI = {"Li1":0.491, "Li25":1.245}

# ---- 1) undoped B-10 block ------------------------------------------------
a = s.index("  // ============================================================\n  // UNDOPED HEXABORIDES \u2014 100% B-10")
b = s.index("  // ============================================================\n  // LI-DOPED HEXABORIDES \u2014 NATURAL BORON")
new1 = """  // ============================================================
  // UNDOPED HEXABORIDES \u2014 100% B-10
  // Same unit-cell volume as the natural-boron compound: only the mass of
  // the formula unit changes (6 x 10.013 instead of 6 x 10.811 g/mol), so
  // rho(B-10) = rho(natural) x M(B-10) / M(natural).
  // ============================================================
"""
for k,(el,mm,rho) in met.items():
    Mn = mm + 6*mB; Mb = mm + 6*mB10
    r = round(rho*Mb/Mn, 4)
    new1 += f"""  // {k}B6_B10: {rho:.2f} x {Mb:.3f} / {Mn:.3f} = {r:.4f} g/cm3
  fCaB6_B10 = new G4Material("CaB6_B10", 2.44*g/cm3, 2);
""".replace("fCaB6_B10", f"f{k}B6_B10").replace("CaB6_B10\"", f"{k}B6_B10\"").replace("2.44*g/cm3", f"{r:.4f}*g/cm3")
    new1 += f"  f{k}B6_B10->AddElement({el}, 1);\n  f{k}B6_B10->AddElement(elBoron_B10, 6);\n\n"
s = s[:a] + new1 + s[b:]

# ---- 2) Li-doped B-10 block ------------------------------------------------
a = s.index("  // ============================================================\n  // LI-DOPED HEXABORIDES \u2014 100% B-10")
b = s.index("  // ============================================================\n  // SUPPORT MATERIALS")
new2 = """  // ============================================================
  // LI-DOPED HEXABORIDES \u2014 100% B-10
  // M(B-10) = 10.013 g/mol. Li mass per MB6: 0.491 g/mol (1.0 at%) and
  // 1.245 g/mol (2.5 at%), the same values as for natural boron.
  // Density at constant unit-cell volume of the natural undoped compound:
  //   rho = rho_undoped(natural) x M(B-10 doped) / M(natural undoped).
  // ============================================================
"""
for k,(el,mm,rho) in met.items():
    Mn = mm + 6*mB
    for tag,mli in LI.items():
        Mb = mm + 6*mB10 + mli
        r = round(rho*Mb/Mn, 4)
        name = f"{k}B6_B10_{tag}"
        new2 += f"""  // {name}: M = {mm:.3f} + 60.078 + {mli:.3f} = {Mb:.3f} g/mol; rho = {rho:.2f} x {Mb:.3f} / {Mn:.3f}
  f{name} = new G4Material("{name}", {r:.4f}*g/cm3, 3);
  f{name}->AddElement({el},         {mm:.3f}/{Mb:.3f});
  f{name}->AddElement(elBoron_B10,   60.078/{Mb:.3f});
  f{name}->AddElement(elLi,           {mli:.3f}/{Mb:.3f});

"""
s = s[:a] + new2 + s[b:]

# ---- 3) comment on the source of the undoped densities --------------------
old = "  // Densities: measured values for laboratory samples."
assert s.count(old) == 1
s = s.replace(old, "  // Densities: Materials Project (calculated) values; see README.txt.")
p.write_text(s)
print("materials patched")
