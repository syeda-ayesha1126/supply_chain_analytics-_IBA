"""Rebuild everything and package the LMS / GitHub ZIP.
python -I make_zip.py <Chili_Mili_v1.0 folder (00_BOM_v1.0 + 01_Inventory)>
Steps: generate (seed 42) -> validate (111 checks) -> analytics (KPIs, LP, scenarios) -> docs (dictionary, KPI catalogue, validation report) -> Excel workbook -> ZIP.
"""
import sys, os, subprocess, shutil, zipfile, glob
V1 = os.path.abspath(sys.argv[1]); H = os.path.dirname(os.path.abspath(__file__)); py = sys.executable
p = lambda *a: os.path.join(H, *a)
for d in ("data", "analytics"): shutil.rmtree(p(d), ignore_errors=True)
run = lambda *a: subprocess.run([py, "-I", *a], check=True)
run(p("generate_s2p.py"), V1, p("data"))
run(p("validate_s2p.py"), p("data"), V1)
run(p("analytics_s2p.py"), p("data"), p("analytics"))
run(p("build_docs.py"), p("data"), p("docs"))
os.makedirs(p("excel"), exist_ok=True)
run(p("build_excel.py"), p("data"), p("analytics"), p("excel", "Chili_Mili_S2P_Analysis.xlsx"), V1)
rc = glob.glob("/root/.claude/skills/synced/*/xlsx/scripts/recalc.py")   # optional: cache formula values with LibreOffice
if rc: subprocess.run([py, rc[0], p("excel", "Chili_Mili_S2P_Analysis.xlsx"), "300"], check=False, stdout=subprocess.DEVNULL)
if shutil.which("node") and os.path.exists(p("docs", "build_recommendation.js")):
    subprocess.run(["node", p("docs", "build_recommendation.js"), p("docs", "Management_Recommendation.docx")], check=False)
shutil.copy(p("docs", "README.md"), p("README.md"))
z = p("Chili_Mili_Milestone4_Submission.zip")
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
    for root, _, files in os.walk(H):
        for n in files:
            q = os.path.join(root, n)
            if n.endswith(".zip") or "__pycache__" in q or n.startswith("."): continue
            f.write(q, os.path.join("Chili_Mili_Milestone4", os.path.relpath(q, H)))
print("wrote", z)
