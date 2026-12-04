from artifact_tool import Workbook, SpreadsheetFile
import csv,pathlib
p=pathlib.Path(__file__).resolve().parent; w=Workbook.create()
for f in sorted(p.glob('*.csv')):
 s=w.worksheets.add(f.stem[:31]); rows=list(csv.reader(f.open())); a=[rows[0]]
 for r in rows[1:]:
  out=[]
  for v in r:
   try: out.append(float(v) if '.' in v else int(v))
   except: out.append(v or None)
  a.append(out)
 rg=s.get_range_by_indexes(0,0,len(a),len(a[0]));rg.values=a;rg.format.column_width=19
 s.get_range_by_indexes(0,0,1,len(a[0])).format={'fill':'#173C60','font':{'bold':True,'color':'#FFFFFF'},'row_height':30,'wrap_text':True};s.freeze_panes.freeze_rows(1)
 if f.stem=='Requirements_1000':
  s.get_range('I1').values=[['Base cost PKR']];s.get_range('I2:I19').formulas=[[f'=F{i}*H{i}'] for i in range(2,20)];s.get_range('I20').formulas=[['=SUM(I2:I19)']];s.get_range('D2:I20').set_number_format('0.000');s.get_range('I1').format={'fill':'#173C60','font':{'bold':True,'color':'#FFFFFF'}}
 if f.stem=='bom_lines':
  s.get_range('V:V').format.column_width=40
  s.get_range('M2:M22').set_number_format('0.000000')
SpreadsheetFile.export_xlsx(w).save(str(p/'Chili_Mili_BOM_v1.xlsx'))
print(w.inspect({'kind':'table','range':'Requirements_1000!D17:I20','include':'values,formulas'}).ndjson)
