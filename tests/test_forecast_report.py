import hashlib
import io
import struct
import unittest
import zipfile
from forecast_report import parse_forecast, COLUMNS, MAX_CSV, MAX_DOWNLOAD

HEADER = ','.join(COLUMNS) + '\n'
ROW = '12/21/2026 23:55,CENTEREAST,-12.340,A,N,N\n'


def packed(data, name='forecast.csv', compression=zipfile.ZIP_DEFLATED):
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', compression) as z:
        z.writestr(name, data)
    return out.getvalue()


class ForecastTests(unittest.TestCase):
    def test_raw_and_zip_preserve_values_and_provenance(self):
        raw = (HEADER + ROW).encode()
        for b in [raw, packed(raw)]:
            x = parse_forecast(b)
            self.assertEqual(x['sha256'], hashlib.sha256(b).hexdigest())
            self.assertEqual(x['csv_sha256'], hashlib.sha256(raw).hexdigest())
            self.assertEqual(list(x['rows'][0].values()), ROW.strip().split(','))
            self.assertIsNone(x['measurement_timezone_conversion'])
            self.assertEqual(x['total_rows'], 1)
        extra=ROW.replace('12/21/2026 23:55','12/22/2026 00:00').replace('CENTEREAST','NEW_REGION').replace(',A,',',NEW_MODEL,').replace('-12.340','+1.2E+3')
        out=parse_forecast((HEADER+ROW+extra+ROW.replace('-12.340','-0')).encode())
        self.assertEqual([v['Value'] for v in out['rows']],['-12.340','+1.2E+3','-0'])
        self.assertEqual(out['rows'][1]['Model'],'NEW_MODEL')
        self.assertEqual(out['rows'][0]['InUseFlag'],'N')
        self.assertEqual(out['total_rows'],3)

    def test_output_limit_validates_trailing_rows(self):
        x = parse_forecast((HEADER + ROW * 3).encode(), 1)
        self.assertEqual((x['total_rows'], x['returned_rows'], x['truncated']), (3, 1, True))
        with self.assertRaises(ValueError):
            parse_forecast((HEADER + ROW + ROW.replace('-12.340', 'NaN')).encode(), 1)

    def test_strict_input_and_limit_types(self):
        for limit in [True, False, 0, 1001, 1.0, '1', None]:
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                parse_forecast((HEADER + ROW).encode(), limit)
        for raw in ['text', bytearray(b'text'), b'x' * (MAX_DOWNLOAD + 1)]:
            with self.assertRaises(ValueError):
                parse_forecast(raw)

    def test_schema_encoding_and_width(self):
        for raw in [b'', HEADER.encode(), (HEADER.replace('InUseFlag', 'Selected') + ROW).encode(),
                    (HEADER + ROW.rstrip() + ',extra').encode(),
                    (HEADER + ROW.replace('CENTEREAST', 'x' * 1025)).encode(), b'\xff',
                    (HEADER + ROW).encode('utf-16'), (HEADER + ROW).encode() + b'\0']:
            with self.subTest(size=len(raw)), self.assertRaises(ValueError):
                parse_forecast(raw)

    def test_dates_flags_and_numeric_rejection(self):
        for old, new in [('12/21/2026 23:55', '02/30/2026 14:20'),
                         ('12/21/2026 23:55', '12/21/2026 24:00'),
                         ('12/21/2026 23:55', '1/21/2026 14:20'), ('N', 'X'), (',A,N,N', ',A,X,N'), (',A,N,N', ',A,N,X'),
                         ('-12.340', 'Infinity'), ('-12.340', 'NaN'),
                         ('-12.340', ' 1'), ('-12.340', '1_000'), ('-12.340', '')]:
            with self.subTest(new=new), self.assertRaises(ValueError):
                parse_forecast((HEADER + ROW.replace(old, new)).encode())
        raw = HEADER + ROW.replace('12/21/2026 23:55', '11/01/2026 01:30')
        raw += ROW.replace('12/21/2026 23:55', '11/01/2026 01:30').replace(',N', ',Y')
        self.assertEqual(parse_forecast(raw.encode())['total_rows'], 2)
        for old,new in [('CENTEREAST',' '),(',A,',',,')]:
            with self.assertRaises(ValueError):parse_forecast((HEADER+ROW.replace(old,new)).encode())

    def test_row_and_expansion_boundaries(self):
        self.assertEqual(parse_forecast((HEADER + ROW * 1000).encode(), 1000)['returned_rows'], 1000)
        with self.assertRaises(ValueError):
            parse_forecast((HEADER + ROW * 1001).encode())
        raw = (HEADER + ROW).encode()
        exact = raw + b'\n' * (MAX_CSV - len(raw))
        self.assertEqual(parse_forecast(packed(exact))['total_rows'], 1)
        for b in [exact + b'\n', packed(exact + b'\n')]:
            with self.assertRaises(ValueError):
                parse_forecast(b)

    def test_unsafe_and_multiple_archive_members(self):
        for name in ['../forecast.csv', '/forecast.csv', 'a\\forecast.csv', 'C:forecast.csv', 'forecast.xml']:
            with self.subTest(name=name), self.assertRaises(ValueError):
                parse_forecast(packed((HEADER + ROW).encode(), name))
        out = io.BytesIO()
        with zipfile.ZipFile(out, 'w') as z:
            z.writestr('a.csv', HEADER + ROW)
            z.writestr('b.csv', HEADER + ROW)
        with self.assertRaises(ValueError):
            parse_forecast(out.getvalue())
        info = zipfile.ZipInfo('link.csv'); info.create_system = 3
        info.external_attr = (0o120777 << 16)
        with self.assertRaises(ValueError):
            parse_forecast(packed(b'target', info))

    def test_archive_errors_and_unsupported_compression(self):
        for b in [b'PKbroken', packed((HEADER + ROW).encode(), compression=zipfile.ZIP_BZIP2)]:
            with self.assertRaises(ValueError):
                parse_forecast(b)
        raw = bytearray(packed((HEADER + ROW).encode(), compression=zipfile.ZIP_STORED))
        local = raw.index(b'PK\x03\x04'); central = raw.index(b'PK\x01\x02')
        struct.pack_into('<H', raw, local + 6, 1); struct.pack_into('<H', raw, central + 8, 1)
        with self.assertRaises(ValueError):
            parse_forecast(bytes(raw))


if __name__ == '__main__':
    unittest.main()
