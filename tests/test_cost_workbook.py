"""Synthetic container acceptance tests; these are not live integration evidence."""
import io
import pathlib
import sys
import unittest
import zipfile
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import cost_workbook as cw


def parts():
    ns = cw.SHEET_NS
    return {'[Content_Types].xml': b'<Types/>',
            '_rels/.rels': ('<Relationships xmlns="' + cw.REL_NS + '"/>').encode(),
            'xl/_rels/workbook.xml.rels': ('<Relationships xmlns="' + cw.REL_NS + '"/>').encode(),
            'xl/workbook.xml': (f'<workbook xmlns="{ns}"><sheets>'
                                '<sheet name="Report Info"/>'
                                '<sheet name="Transmission Interconnect Cost"/>'
                                '</sheets></workbook>').encode()}


def zipped(items=None, compression=zipfile.ZIP_DEFLATED):
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w', compression) as z:
        for name, raw in (items or parts()).items():
            z.writestr(name, raw)
    return b.getvalue()


class CostContainerTests(unittest.TestCase):
    def test_accepts_profile_but_does_not_claim_cells(self):
        p = parts(); p['xl/media/logo.png'] = b'not decoded or executed'
        for method in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
            result = cw.preflight_cost_workbook(zipped(p, method))
            self.assertEqual(result['member_count'], 5)
            self.assertEqual(result['expanded_bytes'], sum(map(len, p.values())))
            self.assertIn('cells unvalidated', result['scope'])

    def test_download_boundary_and_type(self):
        b = zipped()
        with patch.object(cw, 'MAX_DOWNLOAD', len(b)):
            cw.preflight_cost_workbook(b)
        with patch.object(cw, 'MAX_DOWNLOAD', len(b)-1):
            self.assertRaises(ValueError, cw.preflight_cost_workbook, b)
        for value in (None, bytearray(b), b'not a zip'):
            self.assertRaises(ValueError, cw.preflight_cost_workbook, value)

    def test_expanded_and_member_boundaries(self):
        p = parts(); size = sum(map(len, p.values()))
        with patch.object(cw, 'MAX_EXPANDED', size):
            cw.preflight_cost_workbook(zipped(p))
        with patch.object(cw, 'MAX_EXPANDED', size-1):
            self.assertRaises(ValueError, cw.preflight_cost_workbook, zipped(p))
        with patch.object(cw, 'MAX_MEMBERS', 3):
            self.assertRaises(ValueError, cw.preflight_cost_workbook, zipped(p))

    def test_rejects_paths_and_unsupported_parts(self):
        for name in ('../bad.xml', '/bad.xml', 'xl/./bad.xml', 'xl//bad.xml',
                     'xl\\bad.xml', 'C:bad.xml', 'xl/vbaProject.bin', 'XL/WORKBOOK.XML'):
            with self.subTest(name=name):
                p = parts(); p[name] = b'<x/>'
                self.assertRaises(ValueError, cw.preflight_cost_workbook, zipped(p))

    def test_rejects_external_and_active_relationships(self):
        for target, mode, kind in [('https://example.com/x','External','worksheet'),
                                   ('file:///x','Internal','worksheet'),
                                   ('x','Internal','vbaProject')]:
            p = parts(); p['_rels/.rels'] = (f'<Relationships xmlns="{cw.REL_NS}">'
                f'<Relationship Target="{target}" TargetMode="{mode}" Type="{kind}"/>'
                '</Relationships>').encode()
            self.assertRaises(ValueError, cw.preflight_cost_workbook, zipped(p))

    def test_rejects_xml_entities_and_alternate_encoding(self):
        for raw in (b'<!DOCTYPE x [<!ENTITY a "hi">]><x/>', b'<broken>',
                    '<x/>'.encode('utf-16')):
            p = parts(); p['docProps/core.xml'] = raw
            self.assertRaises(ValueError, cw.preflight_cost_workbook, zipped(p))

    def test_rejects_formula_in_any_xml_part(self):
        p = parts(); p['xl/worksheets/sheet1.xml'] = (
            f'<worksheet xmlns="{cw.SHEET_NS}"><f>1+1</f></worksheet>').encode()
        self.assertRaises(ValueError, cw.preflight_cost_workbook, zipped(p))

    def test_rejects_missing_or_wrong_sheets(self):
        p = parts(); del p['_rels/.rels']
        self.assertRaises(ValueError, cw.preflight_cost_workbook, zipped(p))
        p = parts(); p['xl/workbook.xml'] = p['xl/workbook.xml'].replace(b'Report Info', b'Other')
        self.assertRaises(ValueError, cw.preflight_cost_workbook, zipped(p))

    def test_rejects_unsupported_compression_and_symlink(self):
        self.assertRaises(ValueError, cw.preflight_cost_workbook, zipped(compression=zipfile.ZIP_BZIP2))
        b = io.BytesIO()
        with zipfile.ZipFile(b, 'w') as z:
            for n, raw in parts().items(): z.writestr(n, raw)
            info = zipfile.ZipInfo('xl/link.xml'); info.create_system=3
            info.external_attr = 0o120777 << 16; z.writestr(info, b'<x/>')
        self.assertRaises(ValueError, cw.preflight_cost_workbook, b.getvalue())


def cell_book(cells='<c r="A1" t="s"><v>0</v></c>', date1904='0'):
    p = parts(); ns = cw.SHEET_NS
    p['xl/workbook.xml'] = (f'<workbook xmlns="{ns}" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f'<workbookPr date1904="{date1904}"/><sheets>'
        '<sheet name="Report Info" r:id="r1"/>'
        '<sheet name="Transmission Interconnect Cost" r:id="r2"/>'
        '</sheets></workbook>').encode()
    p['xl/_rels/workbook.xml.rels'] = (f'<Relationships xmlns="{cw.REL_NS}">'
        '<Relationship Id="r1" Type="urn:test/worksheet" Target="worksheets/a.xml"/>'
        '<Relationship Id="r2" Type="urn:test/worksheet" Target="worksheets/b.xml"/>'
        '</Relationships>').encode()
    p['xl/sharedStrings.xml'] = (f'<sst xmlns="{ns}"><si><t>INR</t></si></sst>').encode()
    for name in ['a','b']:
        p[f'xl/worksheets/{name}.xml'] = (f'<worksheet xmlns="{ns}">'
            f'<sheetData><row r="1">{cells}</row></sheetData></worksheet>').encode()
    return p


class CostRawCellTests(unittest.TestCase):
    def test_keeps_numeric_lexemes_strings_and_missing_cells(self):
        cells=('<c r="A1" t="s"><v>0</v></c>'
               '<c r="G1"><v>-0.000000000000000000001</v></c>'
               '<c r="H1"><v>0</v></c><c r="I1"/>')
        result=cw.read_cost_workbook_cells(zipped(cell_book(cells)))
        got=result['sheets'][1]['rows'][0]['cells']
        self.assertEqual(got[0]['text'],'INR')
        self.assertEqual([c['raw_value'] for c in got[1:]],['-0.000000000000000000001','0',None])
        self.assertIn('semantics unvalidated',result['scope'])

    def test_preserves_both_date_systems_without_date_inference(self):
        for flag, expected in [('0','1900'),('1','1904')]:
            r=cw.read_cost_workbook_cells(zipped(cell_book('<c r="F1"><v>60</v></c>',flag)))
            self.assertEqual(r['date_system'],expected)
            self.assertEqual(r['sheets'][1]['rows'][0]['cells'][0]['raw_value'],'60')
        self.assertRaises(ValueError,cw.read_cost_workbook_cells,zipped(cell_book(date1904='bad')))

    def test_inline_strings_and_exact_field_boundary(self):
        for n in [2048,2049]:
            b=zipped(cell_book('<c r="A1" t="inlineStr"><is><t>'+('x'*n)+'</t></is></c>'))
            if n==2048:
                self.assertEqual(len(cw.read_cost_workbook_cells(b)['sheets'][0]['rows'][0]['cells'][0]['text']),n)
            else:self.assertRaises(ValueError,cw.read_cost_workbook_cells,b)

    def test_rejects_bad_refs_duplicate_cells_and_outside_columns(self):
        for cells in ['<c r="J1"/>','<c r="A2"/>','<c r="A1"/><c r="A1"/>']:
            self.assertRaises(ValueError,cw.read_cost_workbook_cells,zipped(cell_book(cells)))

    def test_rejects_bad_string_numeric_and_cell_types(self):
        for cells in ['<c r="A1" t="s"><v>1</v></c>',
                      '<c r="A1" t="s"><v>-1</v></c>',
                      '<c r="A1"><v>NaN</v></c>',
                      '<c r="A1" t="b"><v>1</v></c>',
                      '<c r="A1"><v>1</v><v>2</v></c>']:
            self.assertRaises(ValueError,cw.read_cost_workbook_cells,zipped(cell_book(cells)))

    def test_rejects_row_overflow_and_duplicate_row(self):
        for body in ['<row r="1021"/>','<row r="1"/><row r="1"/>']:
            p=cell_book();p['xl/worksheets/a.xml']=(f'<worksheet xmlns="{cw.SHEET_NS}"><sheetData>{body}</sheetData></worksheet>').encode()
            self.assertRaises(ValueError,cw.read_cost_workbook_cells,zipped(p))

    def test_styles_are_metadata_and_indices_are_bounded(self):
        p=cell_book('<c r="F1" s="1"><v>60</v></c>')
        p['xl/styles.xml']=(f'<styleSheet xmlns="{cw.SHEET_NS}"><numFmts>'
            '<numFmt numFmtId="164" formatCode="yyyy-mm-dd"/></numFmts>'
            '<cellXfs><xf numFmtId="0"/><xf numFmtId="164"/></cellXfs></styleSheet>').encode()
        r=cw.read_cost_workbook_cells(zipped(p));self.assertEqual(r['styles'][1]['custom_code'],'yyyy-mm-dd')
        p['xl/worksheets/a.xml']=p['xl/worksheets/a.xml'].replace(b's="1"',b's="2"')
        self.assertRaises(ValueError,cw.read_cost_workbook_cells,zipped(p))

    def test_rejects_missing_and_escaping_sheet_relationship(self):
        for target in ['missing.xml','../../outside.xml']:
            p=cell_book();p['xl/_rels/workbook.xml.rels']=p['xl/_rels/workbook.xml.rels'].replace(b'worksheets/a.xml',target.encode())
            self.assertRaises(ValueError,cw.read_cost_workbook_cells,zipped(p))


if __name__ == '__main__':
    unittest.main()
