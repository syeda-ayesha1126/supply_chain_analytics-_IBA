"""Package the project into one ZIP for the LMS. Run: python src/make_zip.py"""
import zipfile, config as C
out = C.ROOT.parent / "MGT353_Milestone3_Project.zip"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(C.ROOT.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts:
            z.write(p, p.relative_to(C.ROOT.parent))
print("wrote", out)
