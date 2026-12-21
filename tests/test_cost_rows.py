"""Synthetic row semantics; not live integration evidence."""
import unittest
from unittest.mock import patch
from xml.sax.saxutils import escape
import cost_workbook as cw
from test_cost_workbook import cell_book,zipped
LABELS=['INR','Project Name','Interconnecting Entity','POI Location','County','Approved for Energization','Total Cost of Interconnection','Contribution in aid of construction (CIAC)','Above-allowance costs']
def text_cell(c,r,v):return f'<c r="{c}{r}" t="inlineStr"><is><t>{escape(v)}</t></is></c>'
def book(records=None,flag='0',labels=None,header_row=9,duplicate=False):
 records=records if records is not None else [('40729','-0.000000000000000000001','0',None)]
 def header(r):return f'<row r="{r}">'+''.join(text_cell(c,r,v) for c,v in zip('ABCDEFGHI',labels or LABELS))+'</row>'
 body=header(header_row)
 for i,values in enumerate(records,header_row+1):
  cells=''.join(text_cell(c,i,v) for c,v in zip('ABCDE',['ID1','P','E','POI','County']))
  cells+=''.join(f'<c r="{c}{i}">'+('' if v is None else f'<v>{v}</v>')+'</c>' for c,v in zip('FGHI',values));body+=f'<row r="{i}">{cells}</row>'
 if duplicate:body+=header(20)
 p=cell_book(date1904=flag);p['xl/worksheets/b.xml']=(f'<worksheet xmlns="{cw.SHEET_NS}"><sheetData>{body}</sheetData></worksheet>').encode();return zipped(p)
class CostRowTests(unittest.TestCase):
 def test_exact_values_and_provenance(self):
  r=cw.read_cost_workbook_rows(book());row=r['rows'][0]
  self.assertEqual(row['costs'],{'G':'-0.000000000000000000001','H':'0','I':None});self.assertEqual(row['approved_for_energization']['date'],'2011-07-05');self.assertEqual(row['row'],10);self.assertEqual(row['cells'][5]['raw_value'],'40729');self.assertIsNone(r['reporting_month'])
 def test_both_date_systems(self):
  for flag,serial in [('0','40729'),('1','39267')]:self.assertEqual(cw.read_cost_workbook_rows(book([(serial,'1','0','0')],flag))['rows'][0]['approved_for_energization']['date'],'2011-07-05')
  self.assertEqual(cw.read_cost_workbook_rows(book([('0','1','0','0')],'1'))['rows'][0]['approved_for_energization']['date'],'1904-01-01')
 def test_placeholder_missing_and_boundary(self):
  for serial in [None,'0','1','59','60','61','366']:
   d=cw.read_cost_workbook_rows(book([(serial,'1','0','0')]))['rows'][0]['approved_for_energization'];self.assertIsNone(d['date']);self.assertEqual(d['reason'],'missing' if serial is None else '1900_placeholder')
  self.assertEqual(cw.read_cost_workbook_rows(book([('367','1','0','0')]))['rows'][0]['approved_for_energization']['date'],'1901-01-01')
 def test_rejects_bad_date_numbers(self):
  for serial in ['1.5','-1','1e1000']:self.assertRaises(ValueError,cw.read_cost_workbook_rows,book([(serial,'0','0','0')]))
 def test_schema_drift_duplicate_and_prefix_limit(self):
  bad=LABELS.copy();bad[5]='Commercial Operation'
  for b in [book(labels=bad),book(header_row=21),book(duplicate=True)]:self.assertRaises(ValueError,cw.read_cost_workbook_rows,b)
 def test_validate_before_truncation_and_duplicate_inr(self):
  self.assertRaises(ValueError,cw.read_cost_workbook_rows,book([('40729','1','0','0'),('40729','NaN','0','0')]),1)
  b=book([('40729','1','0','0')]*2);r=cw.read_cost_workbook_rows(b,1);self.assertEqual(r['total_rows'],2);self.assertTrue(r['truncated']);self.assertEqual([x['inr'] for x in cw.read_cost_workbook_rows(b)['rows']],['ID1','ID1'])
  with patch.object(cw,'MAX_COST_ROWS',1):self.assertRaises(ValueError,cw.read_cost_workbook_rows,b)
 def test_limit_types_and_boundaries(self):
  for limit in [True,1.0,0,1001,None]:self.assertRaises(ValueError,cw.read_cost_workbook_rows,book(),limit)
  self.assertEqual(cw.read_cost_workbook_rows(book(),1000)['total_rows'],1)
 def test_rejects_text_cost_and_preserves_blank_cost(self):
  import io,zipfile
  with zipfile.ZipFile(io.BytesIO(book())) as z:p={n:z.read(n) for n in z.namelist()}
  original=b'<c r="G10"><v>-0.000000000000000000001</v></c>'
  p['xl/worksheets/b.xml']=p['xl/worksheets/b.xml'].replace(original,text_cell('G',10,'1').encode());self.assertRaises(ValueError,cw.read_cost_workbook_rows,zipped(p))
  p['xl/worksheets/b.xml']=p['xl/worksheets/b.xml'].replace(text_cell('G',10,'1').encode(),text_cell('G',10,' ').encode());self.assertIsNone(cw.read_cost_workbook_rows(zipped(p))['rows'][0]['costs']['G'])
 def test_rejects_missing_identifier_and_calendar_overflow(self):
  import io,zipfile
  with zipfile.ZipFile(io.BytesIO(book())) as z:p={n:z.read(n) for n in z.namelist()}
  p['xl/worksheets/b.xml']=p['xl/worksheets/b.xml'].replace(text_cell('A',10,'ID1').encode(),text_cell('A',10,' ').encode());self.assertRaises(ValueError,cw.read_cost_workbook_rows,zipped(p))
  for flag,maximum in [('0','2958465'),('1','2957003')]:
   self.assertEqual(cw.read_cost_workbook_rows(book([(maximum,'0','0','0')],flag))['rows'][0]['approved_for_energization']['date'],'9999-12-31')
   self.assertRaises(ValueError,cw.read_cost_workbook_rows,book([(str(int(maximum)+1),'0','0','0')],flag))
