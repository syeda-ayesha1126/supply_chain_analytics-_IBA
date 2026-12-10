// Management recommendation (1-2 pages). node build_recommendation.js <out.docx>
const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, AlignmentType, LevelFormat, BorderStyle } = require("docx");
const out = process.argv[2];
const F = "Arial";
const p = (t, o = {}) => new Paragraph({ spacing: { after: 80 }, ...o, children: (Array.isArray(t) ? t : [t]).map(x => typeof x === "string" ? new TextRun({ text: x, font: F, size: 20 }) : x) });
const b = (t) => new TextRun({ text: t, font: F, size: 20, bold: true });
const h = (t) => new Paragraph({ spacing: { before: 140, after: 60 }, keepNext: true, children: [new TextRun({ text: t, font: F, size: 23, bold: true, color: "1F3A5F" })] });
const bul = (t) => new Paragraph({ numbering: { reference: "b", level: 0 }, spacing: { after: 40 }, children: (Array.isArray(t) ? t : [t]).map(x => typeof x === "string" ? new TextRun({ text: x, font: F, size: 20 }) : x) });
const W = [2900, 2050, 2050, 2050];
const cell = (t, w, head) => new TableCell({ width: { size: w, type: WidthType.DXA }, shading: head ? { type: ShadingType.CLEAR, fill: "1F3A5F" } : undefined,
  margins: { top: 40, bottom: 40, left: 80, right: 80 }, children: [new Paragraph({ children: [new TextRun({ text: t, font: F, size: 18, bold: !!head, color: head ? "FFFFFF" : "000000" })] })] });
const row = (cells, head) => new TableRow({ children: cells.map((c, i) => cell(c, W[i], head)) });
const table = new Table({ width: { size: 9050, type: WidthType.DXA }, columnWidths: W, rows: [
  row(["Gelatin (RM-003), per year", "Current: single source, 2-wk stock", "Dual source 70/30 (LP)", "Recommended: single source + 8-wk buffer"], true),
  row(["Extra cost, no outage", "–", "PKR 0.87 m", "PKR 0.71 m"]),
  row(["Chili Mili pouches lost in an 8-week outage", "185,859", "89,212", "0"]),
  row(["Extra cost if PKR/USD +15%", "–", "PKR 2.26 m (2nd source imported)", "PKR 0.71 m (no FX exposure)"]),
  row(["Break-even yearly outage probability", "–", "29%", "12%"]) ] });
const doc = new Document({
  numbering: { config: [{ reference: "b", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 220 } } } }] }] },
  styles: { default: { document: { run: { font: F, size: 20 } } } },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1000, bottom: 1000, left: 1100, right: 1100 } } }, children: [
    new Paragraph({ spacing: { after: 40 }, children: [new TextRun({ text: "Management recommendation: Chili Mili procurement and sourcing", font: F, size: 30, bold: true })] }),
    p([new TextRun({ text: "Ismail Industries Ltd (PSX: ISIL) · Candyland Chili Mili 18 g · IBA MGT-353 Milestone 4 · Individual submission · Repository: https://github.com/syeda-ayesha1126/supply_chain_analytics-_IBA", font: F, size: 17, color: "555555" })]),
    p([new TextRun({ text: "Illustrative model built from public information and synthetic data. Not company internal data.", font: F, size: 17, italics: true, color: "9C2A00" })],
      { border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: "1F3A5F", space: 4 } } }),
    h("Decision requested"),
    p([b("Hold 8 weeks of safety stock of halal gelatin (RM-003), now 2 weeks, and qualify a dormant second gelatin source without awarding it volume. "),
       "Cost: about PKR 0.71 m a year (2.5% of gelatin spend). Apply the same buffer to the other strategic/bottleneck materials (glucose, tamarind flavour, colour blend, ascorbic acid) once the gelatin step is in place (≈PKR 1.27 m a year for all five)."]),
    h("Why: where money and time are lost (24 months, 10,000 PO lines, PKR 185.1 m committed)"),
    bul([b("Supply continuity, not price, is the biggest exposure. "), "Gelatin is 28% of spend and single-sourced from SUP-024. An 8-week outage with 2 weeks of stock stops about 185,900 Chili Mili pouches (1.2 m pouch-equivalents across Candyland)."]),
    bul([b("Savings leak after negotiation. "), "Negotiated savings PKR 10.40 m; realised on invoices PKR 9.50 m (91%). Leakage PKR 0.58 m, off-contract buying 4.8% of non-MRO spend (PKR 7.38 m, PKR 0.45 m price premium)."]),
    bul([b("Invoice control is weak. "), "7.5% of invoice lines fail three-way match: suppliers bill rejected quantities (2.3%) and skip agreed volume discounts (2.3%). 13.1% of payments are late (avg 21 days); PKR 0.40 m overdue at cut-off."]),
    bul([b("Delivery is adequate but uneven. "), "OTIF 84.8%, required-by date met 89.0%, 7.1% of lines partially received, 296 open lines (PKR 6.52 m pending), some over 500 days old. Imported critical spares take a median 48–56 days."]),
    h("Options compared under the five brief scenarios"),
    table,
    p(["Under the other scenarios (material +12%, defects ×2, lead time +25%) the buffer keeps a similar premium (PKR 1.3–1.4 m for all five materials) and gives the best modelled OTIF when lead times rise (82.7% vs 79.5%). Dual-sourcing halves the outage loss but turns supply risk into FX risk."], { spacing: { before: 80, after: 80 } }),
    h("What would reverse the recommendation"),
    bul("The yearly chance of an 8-week gelatin outage is below about 12%, or lost contribution is far below the assumed PKR 4 per pouch (range 2–6)."),
    bul("Outages last longer than 8 weeks (the buffer runs out; then a running second source becomes better), or holding cost/shelf life makes 8 weeks of gelatin impractical."),
    bul("A domestic second gelatin source becomes available at or near the current price (dual-sourcing then wins on both risk and FX)."),
    h("Supporting actions for the Procurement Manager"),
    bul("Auto-block invoices where billed quantity > accepted quantity or price ≠ PO net price (including the volume discount); recover open credit notes."),
    bul("No PR-to-PO conversion for BOM materials without an active contract; review and close or cancel PO lines open for more than 90 days."),
    bul("Keep a minimum of one pooled unit of each imported critical spare (print head, sealing jaw, load cell)."),
    h("Independent checks and data needed to validate"),
    p(["Three calculations were rebuilt in Excel independently of Python and match: (1) 19 headline KPIs (KPI_Check, 19/19), (2) the gelatin option model and LP allocation (Gelatin_Decision), (3) Chili Mili PO quantities = 3,325,248 pouches × BOM v1.0 factors for every material (BOM_Check). The Python validation suite passes 111/111 checks."]),
    p(["To validate with real data, IIL would need: SAP/ERP PO, GRN, invoice and payment history for gelatin and other BOM materials; supplier capacity and outage history; actual Chili Mili recipe, yields and contribution margin; gelatin shelf life and warehouse cost; real contract prices, volume tiers and payment terms; and PKR/USD hedging policy."]) ] }] });
Packer.toBuffer(doc).then(buf => fs.writeFileSync(out, buf));
