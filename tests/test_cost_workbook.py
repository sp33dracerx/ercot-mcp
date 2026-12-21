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


if __name__ == '__main__':
    unittest.main()
