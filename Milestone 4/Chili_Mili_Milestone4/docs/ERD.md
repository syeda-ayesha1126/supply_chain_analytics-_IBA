# Entity Relationship Diagram – Chili Mili S2P (BOM v1.0)
Render on GitHub (Mermaid). PK = primary key, FK = foreign key. One-to-many shown as `||--o{`.

```mermaid
erDiagram
    company_sites_departments ||--o{ pr_headers : "site_id = plant_id"
    materials_machines ||--o{ product_bom : "material_id = component_id"
    materials_machines ||--o{ equipment_material_links : "machine / spare"
    product_bom ||--o{ pr_lines : "bom_component_id (Chili Mili only)"
    materials_machines ||--o{ pr_lines : material_id
    pr_headers ||--o{ pr_lines : pr_id
    pr_headers ||--o{ pr_approvals : pr_id
    rfq_events ||--o{ supplier_bids : rfq_id
    supplier_bids ||--|| bid_evaluations : bid_id
    supplier_bids ||--o| sourcing_awards : bid_id
    sourcing_awards ||--|| contracts_price_agreements : award_id
    supplier_master ||--o{ supplier_bids : supplier_id
    supplier_master ||--o{ contracts_price_agreements : supplier_id
    supplier_master ||--o{ po_headers : supplier_id
    contracts_price_agreements ||--o{ po_lines : contract_id
    pr_lines ||--|| po_lines : pr_line_id
    po_headers ||--o{ po_lines : po_id
    po_headers ||--o{ po_approval_history : po_id
    po_headers ||--o{ shipments_asn : po_id
    shipments_asn ||--|| grn_headers : shipment_id
    grn_headers ||--o{ grn_lines : grn_header_id
    po_lines ||--o{ grn_lines : po_line_id
    grn_lines ||--|| quality_inspections : grn_line_id
    quality_inspections ||--o| ncr_cases : inspection_id
    ncr_cases ||--o{ supplier_communications : ncr_id
    ncr_cases ||--o| capa_corrective_actions : ncr_id
    invoice_headers ||--o{ invoice_lines : invoice_id
    grn_lines ||--o| invoice_lines : grn_line_id
    po_lines ||--o{ invoice_lines : po_line_id
    invoice_lines ||--o| three_way_match_exceptions : invoice_line_id
    invoice_lines ||--o| credit_debit_notes : invoice_line_id
    invoice_lines ||--o{ payment_allocations : invoice_line_id
    payment_headers ||--o{ payment_allocations : payment_id
    po_lines ||--|| p2p_po_line_fact : "po_line_id (fact grain)"
    fx_rates_daily ||--o{ po_headers : "issue_date (USD)"
```

Grain rule: **p2p_po_line_fact** = one row per PO line; GRN, invoice and payment facts are aggregated to `po_line_id` before joining.
