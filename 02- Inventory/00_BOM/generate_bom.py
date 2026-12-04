import csv, math, random, pathlib
random.seed(42)
P=pathlib.Path(__file__).resolve().parent
T={}
def tab(n,h,r): T[n]=(h.split('|'),r)
products=[['FG-CM-CASE','Shipping carton','pcs',288],['FG-CM-BOX','Display box','pcs',24],['FG-CM-018','18 g retail pouch','pcs',1],['SFG-JELLY','Bulk jelly','kg',None]]
tab('product_master','sku|name|uom|packs_per_full_unit',products)
raw=[('Glucose syrup',9.75,180,250,3,7),('Sugar',5.1,160,500,3,7),('Halal gelatin',1.25,1800,25,20,45),('Corn starch',.5,180,25,3,10),('Process water',2.8,.3,0,0,0),('Citric acid',.14,450,25,10,30),('Lactic acid',.08,600,25,10,30),('Fumaric acid',.05,650,25,10,30),('Red chilli powder',.08,900,10,5,10),('Tamarind flavour',.05,2000,5,10,30),('Food colour blend',.01,3000,1,15,30),('Vegetable fat',.08,500,20,3,7),('Ascorbic acid',.01,2200,1,15,30)]
pack=[('Printed film','kg',650,100,7,15),('Display box','pcs',12,500,5,10),('Shipping carton','pcs',100,100,3,7),('Tape','m',3,1000,2,5),('Shipping label','pcs',2,500,2,5)]
M={}; S=[]
for i,(n,q,c,m,l,h) in enumerate(raw,1):
 k=f'RM-{i:03}'; M[k]=[k,n,'ingredient','kg',c,m,l,h,'internal utility' if i==5 else 'purchased','ASSUMED']; S.append([k,'Water treatment' if i==5 else 'Food-grade '+n+' supplier','none' if i==5 else 'Domestic/imported; assumed',l,h,m,'kg'])
for i,(n,u,c,m,l,h) in enumerate(pack,1):
 k=f'PKG-{i:03}'; M[k]=[k,n,'packaging',u,c,m,l,h,'purchased','ASSUMED']; S.append([k,'Packaging converter/distributor','Domestic; assumed',l,h,m,u])
cons=[('Lubricant','L',.01),('Detergent','L',.1),('Sanitizer','L',.05),('Cleaning water','L',20),('Coding ink','mL',2),('Gloves','pairs',2)]
for i,(n,u,q) in enumerate(cons,1):
 k=f'CON-{i:03}'; M[k]=[k,n,'consumable',u,None,None,3,7,'purchased' if i!=4 else 'internal utility','ASSUMED']; S.append([k,'Industrial hygiene or consumables supplier','Assumed',3,7,None,u])
eq=['Weighing system','Mixer/cooker','Dosing system','Depositor/moulds','Cooling system','Demoulding system','Form-fill-seal','Checkweigher/metal detector','Carton sealer','Batch coder']; sp=['Load cell','Gasket','Dosing tube','Nozzle','Filter','Bearing','Sealing jaw','Sensor','Roller','Print head']; links=[]
for i,n in enumerate(eq,1):
 k=f'SP-{i:03}'; M[k]=[k,sp[i-1],'MRO','pcs',None,None,7,60,'purchased','ASSUMED']; S.append([k,'Industrial spare parts distributor','Domestic/imported; assumed',7,60,None,'pcs']); links.append([f'EQ-{i:03}',k,'maintenance',None,'pcs','Event based; assumed'])
for i,(n,u,q) in enumerate(cons,1): links.append([f'EQ-{[2,2,2,2,10,6][i-1]:03}',f'CON-{i:03}','consumable',q,u,'Per 1000 packs; illustrative allocation'])
tab('material_master','material_id|name|type|base_uom|unit_cost_PKR|MOQ|lead_low_days|lead_high_days|sourcing|provenance_tag',list(M.values()))
tab('supplier_category_map','material_id|supplier_category|origin|lead_low_days|lead_high_days|MOQ|MOQ_uom',S)
tab('equipment_master','equipment_id|equipment_category|provenance_tag',[[f'EQ-{i:03}',n,'INFERRED; actual installation unknown'] for i,n in enumerate(eq,1)])
tab('equipment_material_links','equipment_id|material_id|link_type|quantity|uom|basis',links)
ops=['Receiving/inspection','Weighing','Cooking','Flavour dosing','Depositing','Cooling/setting','Demoulding','Primary packing/inspection','Display packing','Carton packing']; tab('routing_process','operation_id|sku|operation|equipment_id|provenance_tag',[[f'OP-{i*10:03}', 'SFG-JELLY' if i<=7 else products[10-i][0] if i>=9 else 'FG-CM-018',n,e,'INFERRED'] for i,(n,e) in enumerate(zip(ops,[None,'EQ-001','EQ-002','EQ-003','EQ-004','EQ-005','EQ-006','EQ-007',None,'EQ-009']),1)])
tab('bom_header','bom_id|version|effective_from|parent_sku|output_qty|output_uom',[[f'BOM-{i:03}','1.0','2026-11-30',p[0],1,p[2]] for i,p in enumerate(products,1)])
lines=[]; costs={k:v[4] for k,v in M.items()}; names={p[0]:p[1] for p in products}; units={p[0]:p[2] for p in products}
def line(i,k,q,y,lo,hi):
 p=products[i-1]; m=M.get(k); u=m[3] if m else units[k]; c=costs.get(k); lines.append([f'BOM-{i:03}','1.0','2026-11-30',p[0],k,m[1] if m else names[k],i,m[2] if m else 'assembly',q,p[2],u,1,q/y,100*(1-y),q,m[8] if m else 'internal',m[7] if m else 0,c,m[5] if m else None,'high' if k in ['RM-001','RM-002','RM-003','PKG-001'] else 'medium','ASSUMED','Quantities and yields are modelling inputs; catalogue pack counts only verified',f'{q/lo:.9g}|{q/y:.9g}|{q/hi:.9g}'])
for j,r in enumerate(raw,1): line(4,f'RM-{j:03}',r[1]/18,.98,.99,.96)
costs['SFG-JELLY']=sum(x[12]*x[17] for x in lines)
line(3,'SFG-JELLY',.018,.99,.995,.98);line(3,'PKG-001',.0008,.99*.98,.995*.99,.98*.96)
costs['FG-CM-018']=sum(x[12]*x[17] for x in lines if x[0]=='BOM-003')
line(2,'FG-CM-018',24,1,1,1);line(2,'PKG-002',1,.99,.995,.98)
costs['FG-CM-BOX']=sum(x[12]*x[17] for x in lines if x[0]=='BOM-002')
for k,q,y,lo,hi in [('FG-CM-BOX',12,1,1,1),('PKG-003',1,.99,.995,.98),('PKG-004',1.5,1,1,1),('PKG-005',1,1,1,1)]:line(1,k,q,y,lo,hi)
tab('bom_lines','bom_id|version|effective_from|parent_sku|component_id|component_name|level|component_type|quantity_per_parent|parent_output_uom|component_uom|conversion_factor|gross_usage|scrap_yield_percent|net_requirement|sourcing_type|lead_time_days|unit_cost_PKR|MOQ|criticality|provenance_tag|source_or_assumption|low_base_high_range',sorted(lines,key=lambda x:x[0]))
# Explosion uses partial logistics containers, not fictitious full assemblies.
ex=[]
for j,r in enumerate(raw,1):
 q=r[1];ex.append([f'RM-{j:03}',r[0],'kg',q,q/(.99*.995),q/(.98*.99),q/(.96*.98),r[2]])
for j,(n,u,c,*_) in enumerate(pack,1):
 q=[.8,42,4,6,4][j-1]; ys=[(.995*.99,.99*.98,.98*.96),(.995,.99,.98),(.995,.99,.98),(1,1,1),(1,1,1)][j-1]; vals=[q/y for y in ys]; vals=[math.ceil(v) for v in vals] if u=='pcs' else vals;ex.append([f'PKG-{j:03}',n,u,q,*vals,c])
tab('Requirements_1000','id|name|uom|net_standard|low_gross|base_gross|high_gross|synthetic_unit_cost_PKR',ex)
assert abs(sum(r[1] for r in raw)-1.9-18)<1e-9
assert all(x[4] in M or x[4] in names for x in lines)
assert all(x[12]>=x[14]>=0 for x in lines)
assert all(x[3] in names for x in lines)
assert all(x[4] not in names or [p[0] for p in products].index(x[4])>[p[0] for p in products].index(x[3]) for x in lines)
assert all(x[1] in M for x in links)
for n,(h,r) in T.items():
 with (P/(n+'.csv')).open('w',newline='',encoding='utf-8') as f:
  w=csv.writer(f);w.writerow(h);w.writerows(r)
print('Checks passed; gross ingredients',sum(x[5] for x in ex[:13]))
