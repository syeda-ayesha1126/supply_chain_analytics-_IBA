// Builds docs/Management_Recommendation.docx from outputs/key_numbers.json. Run: node src/build_recommendation.js
const fs = require("fs"), path = require("path");
const { Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell, WidthType, ShadingType, LevelFormat, AlignmentType } = require("docx");
const root = path.join(__dirname, "..");
const K = JSON.parse(fs.readFileSync(path.join(root, "outputs/key_numbers.json")));
const f0 = x => Math.round(x).toLocaleString("en-US"), pct = x => (100 * x).toFixed(1) + "%";
const P = (t, o = {}) => new Paragraph({ spacing: { after: 100 }, ...o, children: [new TextRun({ text: t, ...(o.run || {}) })] });
const Bul = t => new Paragraph({ numbering: { reference: "b", level: 0 }, spacing: { after: 60 }, children: [new TextRun(t)] });
const H = t => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const W = [3400, 2000, 2000, 1626];
const cell = (t, i, head) => new TableCell({ width: { size: W[i], type: WidthType.DXA },
  shading: head ? { type: ShadingType.CLEAR, fill: "1F3864", color: "auto" } : undefined,
  children: [new Paragraph({ children: [new TextRun({ text: t, bold: !!head, color: head ? "FFFFFF" : "000000", size: 18 })] })] });
const rows = [["Measure (modelled, per year)", "As-is (6 DCs)", "Recommended", "Change"],
  ["Total cost incl. lost-sales penalty (PKR)", f0(K.base_cost), f0(K.rec_cost), "-" + f0(K.saving)],
  ["DC fixed cost (PKR)", f0(K.dcfix_b), f0(K.dcfix_r), "-" + f0(K.dcfix_b - K.dcfix_r)],
  ["Cost-to-serve (PKR/pouch)", K.cpu_b.toFixed(2), K.cpu_r.toFixed(2), (K.cpu_r - K.cpu_b).toFixed(2)],
  ["Avg secondary lead time (days)", K.lead_b.toFixed(2), K.lead_r.toFixed(2), "+" + (K.lead_r - K.lead_b).toFixed(2)],
  ["Capacity fill rate", pct(K.fill), pct(K.fill), "unchanged"]];
const table = new Table({ width: { size: 9026, type: WidthType.DXA }, columnWidths: W,
  rows: rows.map((r, ri) => new TableRow({ children: r.map((t, i) => cell(t, i, ri === 0)) })) });
const doc = new Document({
  styles: { default: { document: { run: { font: "Arial", size: 21 } } },
    paragraphStyles: [{ id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { font: "Arial", size: 24, bold: true, color: "1F3864" }, paragraph: { spacing: { before: 160, after: 80 }, keepNext: true } },
      { id: "Title", name: "Title", basedOn: "Normal", run: { font: "Arial", size: 30, bold: true }, paragraph: { spacing: { before: 0, after: 60 }, keepNext: true } }] },
  numbering: { config: [{ reference: "b", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 400, hanging: 260 } } } }] }] },
  sections: [{ properties: { page: { margin: { top: 1080, bottom: 1080, left: 1260, right: 1260 } } }, children: [
    new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun("Management recommendation: Chili Mili distribution network")] }),
    P("MGT-353 Milestone 3 | Ismail Industries Limited (PSX: ISIL) | CandyLand Chili Mili 18 g, BOM v1.0 | GitHub: " + K.repo, { run: { size: 18 } }),
    P("Illustrative model built from public information and synthetic data. Not company internal data.", { run: { italics: true, color: "C00000", size: 18 } }),
    H("Decision"),
    P(`Consolidate finished-goods distribution for Chili Mili from six regional DCs to three (${K.rec_dcs.replace(/\+/g, ", ")}) through a six-month pilot, and do not contract the co-packer at the assumed terms. In the model this saves about PKR ${f0(K.saving)} a year (${pct(K.saving_pct)}), keeps every zone inside its 2-day (Quetta 3-day) delivery window and leaves capacity fill unchanged at ${pct(K.fill)}.`),
    table,
    H("Why"),
    Bul("The as-is zone-to-DC assignment is already optimal when all six DCs stay open (LP result = baseline). The only lever is footprint: each DC carries fixed cost while running at about 22% of throughput capacity."),
    Bul("Faisalabad's central position lets one DC serve Lahore, Gujranwala, Islamabad and Sargodha within one day; Multan covers south Punjab and Peshawar within two days; Karachi is the only DC that can reach Karachi and Hyderabad in time."),
    Bul(`Lost sales (about ${f0(K.lost)} pouches a year) come from HUB capacity (96% average, 100% in peak months), not from the network. A co-packer would remove them but adds about PKR ${f0(K.lpb_extra)} a year at a PKR 60,000/month retainer.`),
    H("Risks and what would reverse the recommendation"),
    Bul("Avoidable DC cost: if the DC cost avoided by removing this SKU is below about 20% of the assumed PKR 18,000-25,000 per DC-month (e.g. a shared multi-SKU warehouse), the model keeps 4-5 DCs. This is the assumption to verify first."),
    Bul(`Site choice is fragile: KHI+ISB+MUX is only about PKR ${f0(K.second_gap)} a year dearer, and lower primary freight or higher DC cost changes the Punjab sites. Savings stay positive in all top-five sensitivity tests (PKR ${f0(K.sens_min)} to ${f0(K.sens_max)} a year).`),
    Bul("Resilience: FSD becomes the bottleneck (about 86% average utilisation). If FSD is lost, the fixed three-DC design cannot meet the service window; fallback is KHI+ISB+MUX. Losing KHI is infeasible for any design, so Karachi needs a back-up bay."),
    Bul("The co-packer becomes worthwhile only if the retainer is removed or halved with a high lost-sale value, or demand grows about 30%."),
    Bul(`Service today: secondary deliveries are ${pct(K.sec_ot)} on time but only ${pct(K.sec_otif)} OTIF. The gap is in-full failures caused by upstream supply, so consolidation will not fix OTIF; the M2 inventory-policy pilot will.`),
    H("Next steps"),
    Bul("Obtain 3PL contracts, lane tariffs and FSD capacity, then re-run the model with real data (one command, seed 42)."),
    Bul("Pilot: move PEW and ISB volume to MUX/FSD for six months; track cost per pouch, OTIF and lead time against the baseline dashboards."),
    Bul("Keep LHR or ISB 3PL space on a call-off contract as FSD contingency; agree a Karachi back-up site."),
  ] }] });
Packer.toBuffer(doc).then(b => { fs.writeFileSync(path.join(root, "docs/Management_Recommendation.docx"), b); console.log("ok"); });
