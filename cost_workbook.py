"""Bounded public-cost XLSX preflight, raw cells and observed row decoding.

Only the limited public cost-workbook profile is accepted. No files are written,
links followed or formulas evaluated. Only the observed row profile is decoded.
No currency, finality, submission dates or operation are inferred. Limits bound
retained input and expanded bytes, not total process memory.
"""
import io
import stat
import zipfile
import zlib
import xml.etree.ElementTree as ET
import hashlib
import posixpath
import re
from decimal import Decimal, InvalidOperation

MAX_DOWNLOAD = 2_000_000
MAX_EXPANDED = 8_000_000
MAX_MEMBERS = 64
REQUIRED = frozenset({'[Content_Types].xml', '_rels/.rels', 'xl/workbook.xml',
                      'xl/_rels/workbook.xml.rels'})
REL_NS = 'http://schemas.openxmlformats.org/package/2006/relationships'
SHEET_NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'


def preflight_cost_workbook(content: bytes) -> dict:
    """Validate the complete archive before returning a small container summary.

    Success establishes container acceptance only. It does not validate cells,
    worksheet dimensions, cost columns, reporting month or the source identity.
    Callers must separately enforce Public catalog/document gates before fetching.
    """
    if not isinstance(content, bytes) or len(content) > MAX_DOWNLOAD:
        raise ValueError('Expected XLSX bytes within 2 MB')
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            members = archive.infolist()
            if not 1 <= len(members) <= MAX_MEMBERS:
                raise ValueError('Unsupported XLSX member count')
            names = set()
            total = 0
            xml_parts = {}
            for info in members:
                name = info.filename
                parts = name.split('/')
                if (info.is_dir() or not name.isascii() or name.startswith('/')
                        or any(p in ('', '.', '..') for p in parts)
                        or '\\' in name or ':' in name or '\x00' in name
                        or info.orig_filename != name or name.casefold() in names
                        or stat.S_ISLNK(info.external_attr >> 16)
                        or info.flag_bits & 1
                        or info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)):
                    raise ValueError('Unsafe or unsupported XLSX member')
                names.add(name.casefold())
                is_xml = name.endswith(('.xml', '.rels'))
                if not is_xml and not (name.startswith('xl/media/') and name.endswith('.png')):
                    raise ValueError('Unsupported XLSX part')
                if info.file_size > MAX_EXPANDED - total:
                    raise ValueError('Expanded XLSX exceeds 8 MB')
                with archive.open(info) as stream:
                    raw = stream.read(MAX_EXPANDED - total + 1)
                total += len(raw)
                if total > MAX_EXPANDED or len(raw) != info.file_size:
                    raise ValueError('Expanded XLSX exceeds bounds')
                if is_xml:
                    # Decode first so UTF-16/32 declarations cannot hide a DTD.
                    if raw.startswith((b'\xff\xfe', b'\xfe\xff')) or b'\x00' in raw:
                        raise ValueError('Only UTF-8 XML is supported')
                    text = raw.decode('utf-8-sig')
                    if '<!DOCTYPE' in text.upper() or '<!ENTITY' in text.upper():
                        raise ValueError('DTD/entity declarations are forbidden')
                    root = ET.fromstring(text)
                    for element in root.iter():
                        if element.tag == '{' + SHEET_NS + '}f':
                            raise ValueError('Formula cells are unsupported')
                        if name.endswith('.rels'):
                            if element.tag not in ('{' + REL_NS + '}Relationships',
                                                   '{' + REL_NS + '}Relationship'):
                                raise ValueError('Unexpected relationship XML')
                            if element.tag.endswith('}Relationship'):
                                target = element.get('Target', '')
                                mode = element.get('TargetMode', 'Internal')
                                kind = element.get('Type', '').lower()
                                if (mode != 'Internal' or not target or ':' in target
                                        or '\\' in target or target.startswith('//')
                                        or any(x in kind for x in ('external', 'vba', 'oleobject'))):
                                    raise ValueError('External/active relationships are forbidden')
                        if name == '[Content_Types].xml':
                            kind = element.get('ContentType', '').lower()
                            if any(x in kind for x in ('macroenabled', 'vba', 'oleobject')):
                                raise ValueError('Active workbook content is forbidden')
                    xml_parts[name] = root
            if not REQUIRED.issubset(xml_parts):
                raise ValueError('Required XLSX parts are missing')
            workbook = xml_parts['xl/workbook.xml']
            if workbook.tag != '{' + SHEET_NS + '}workbook':
                raise ValueError('Unexpected workbook namespace')
            sheets = workbook.findall('{' + SHEET_NS + '}sheets/{' + SHEET_NS + '}sheet')
            labels = [x.get('name') for x in sheets]
            if len(labels) != 2 or set(labels) != {'Report Info', 'Transmission Interconnect Cost'}:
                raise ValueError('Unexpected cost workbook sheets')
            return {'member_count': len(members), 'expanded_bytes': total,
                    'sheet_names': labels, 'scope': 'container_only; cells unvalidated'}
    except (zipfile.BadZipFile, UnicodeError, ET.ParseError, NotImplementedError,
            RuntimeError, EOFError, OverflowError, zlib.error):
        raise ValueError('Invalid or unsupported XLSX container') from None


def read_cost_workbook_cells(content: bytes) -> dict:
    """Read bounded raw cells after container preflight; do not infer cost rows.

    Numeric lexemes and date-system metadata remain unchanged. Styles are raw
    OOXML identifiers/codes, not inferred units. No date conversion, row schema,
    reporting-month reconciliation, sums or final-cost classification is done.
    """
    preflight = preflight_cost_workbook(content)
    ns = '{' + SHEET_NS + '}'
    rid = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        def xml(name):
            return ET.fromstring(archive.read(name))

        def text(element):
            value = ''.join(x.text or '' for x in element.iter(ns+'t'))
            if len(value) > 2048:
                raise ValueError('Cell text exceeds 2048 characters')
            return value

        def integer(value):
            if not value or not value.isascii() or not value.isdigit() or len(value)>6:
                raise ValueError('Invalid unsigned worksheet integer')
            return int(value)

        strings = []
        if 'xl/sharedStrings.xml' in archive.namelist():
            root = xml('xl/sharedStrings.xml')
            if root.tag != ns+'sst':
                raise ValueError('Unexpected shared-string namespace')
            for item in root:
                if item.tag != ns+'si' or len(strings) >= 9180:
                    raise ValueError('Invalid or oversized shared-string table')
                if item.find('.//'+ns+'rPh') is not None:
                    raise ValueError('Phonetic string overlays are unsupported')
                strings.append(text(item))
        styles = []
        formats = {}
        if 'xl/styles.xml' in archive.namelist():
            root = xml('xl/styles.xml')
            if root.tag != ns+'styleSheet':
                raise ValueError('Unexpected styles namespace')
            for item in root.findall(ns+'numFmts/'+ns+'numFmt'):
                number = integer(item.get('numFmtId'))
                code = item.get('formatCode', '')
                if number in formats or len(code)>2048 or len(formats)>=256:
                    raise ValueError('Invalid or oversized number-format table')
                formats[number] = code
            for item in root.findall(ns+'cellXfs/'+ns+'xf'):
                if len(styles)>=256:
                    raise ValueError('Too many cell styles')
                number = integer(item.get('numFmtId', '0'))
                styles.append({'numFmtId':number,'custom_code':formats.get(number)})
        workbook = xml('xl/workbook.xml')
        prop = workbook.find(ns+'workbookPr')
        date1904 = prop.get('date1904', '0') if prop is not None else '0'
        if date1904 not in ('0','1','false','true'):
            raise ValueError('Invalid workbook date system')
        rels = {}
        for item in xml('xl/_rels/workbook.xml.rels'):
            key = item.get('Id')
            if not key or key in rels:
                raise ValueError('Missing or duplicate workbook relationship')
            rels[key] = item
        output = []
        for sheet in workbook.findall(ns+'sheets/'+ns+'sheet'):
            rel = rels.get(sheet.get(rid))
            if rel is None or not rel.get('Type', '').endswith('/worksheet'):
                raise ValueError('Missing worksheet relationship')
            target = posixpath.normpath(posixpath.join('xl',rel.get('Target','')))
            if not target.startswith('xl/worksheets/') or target not in archive.namelist():
                raise ValueError('Unsupported worksheet target')
            root = xml(target)
            if root.tag != ns+'worksheet':
                raise ValueError('Unexpected worksheet namespace')
            rows = []; seen = set(); refs = set()
            for row in root.findall(ns+'sheetData/'+ns+'row'):
                index = integer(row.get('r'))
                if index in seen or not 1<=index<=1020 or len(rows)>=1020:
                    raise ValueError('Duplicate or oversized worksheet row')
                seen.add(index); cells = []
                for cell in row:
                    ref = cell.get('r',''); match = re.fullmatch(r'([A-I])([1-9][0-9]{0,3})',ref)
                    if (cell.tag != ns+'c' or not match or int(match[2])!=index
                            or ref in refs or len(cells)>=9):
                        raise ValueError('Invalid,duplicate or out-of-bounds cell')
                    refs.add(ref); kind = cell.get('t','n'); values = cell.findall(ns+'v')
                    if kind not in ('n','s','inlineStr') or len(values)>1:
                        raise ValueError('Unsupported cell type/value')
                    raw = values[0].text if values else None
                    if raw is not None and len(raw)>2048:
                        raise ValueError('Cell value exceeds 2048 characters')
                    resolved = None
                    if kind=='s':
                        number = integer(raw)
                        if number>=len(strings):
                            raise ValueError('Shared-string index out of range')
                        resolved = strings[number]
                    elif kind=='inlineStr':
                        if values or cell.find(ns+'is') is None:
                            raise ValueError('Invalid inline string')
                        resolved = text(cell.find(ns+'is'))
                    elif raw is not None:
                        try:
                            if not Decimal(raw).is_finite():
                                raise ValueError('Nonfinite numeric cell')
                        except InvalidOperation:
                            raise ValueError('Invalid numeric cell') from None
                    style = integer(cell.get('s','0'))
                    if (styles and style>=len(styles)) or (not styles and style!=0):
                        raise ValueError('Cell style index out of range')
                    cells.append({'reference':ref,'type':kind,'raw_value':raw,
                                  'text':resolved,'style_index':style})
                rows.append({'row':index,'cells':cells})
            output.append({'name':sheet.get('name'),'member':target,'rows':rows})
        return {'sha256':hashlib.sha256(content).hexdigest(),'container':preflight,
                'date_system':'1904' if date1904 in ('1','true') else '1900',
                'styles':styles,'sheets':output,
                'scope':'raw_cells_only; cost/date/row semantics unvalidated'}


MAX_COST_ROWS = 1000
COST_COLUMNS = ('INR', 'Project Name', 'Interconnecting Entity', 'POI Location',
                'County', 'Approved for Energization', 'Total Cost of Interconnection',
                'Contribution in aid of construction (CIAC)', 'Above-allowance costs')


def read_cost_workbook_rows(content: bytes, limit: int = 100) -> dict:
    """Validate the observed nine-column layout; preserve raw cells and exact costs.

    The caller must enforce public catalog/document gates and supply publication
    provenance separately. No reporting month, currency, finality or operation
    is inferred. The full bounded workbook is validated before truncation.
    """
    from datetime import date, timedelta
    from decimal import Decimal
    if type(limit) is not int or not 1 <= limit <= 1000:
        raise ValueError('limit must be an integer from 1 to 1000')
    raw = read_cost_workbook_cells(content)
    source_rows = raw['sheets'][1]['rows']
    headers = [r for r in source_rows
               if tuple(c['text'] for c in r['cells']) == COST_COLUMNS
               and [c['reference'] for c in r['cells']] ==
               [col + str(r['row']) for col in 'ABCDEFGHI']]
    if len(headers) != 1 or headers[0]['row'] > 20:
        raise ValueError('Missing, duplicate or unexpected cost header')
    header = headers[0]['row']

    def blank(c):
        return c is None or (c['raw_value'] is None and c['text'] is None) or (
            c['text'] is not None and not c['text'].strip())

    def number(c):
        if blank(c):
            return None
        if c['type'] != 'n' or c['raw_value'] is None:
            raise ValueError('Expected numeric cost/date cell')
        # Already bounded and checked by the raw decoder; retain the lexeme.
        return c['raw_value']

    def approval(c):
        serial = number(c)
        result = {'date': None, 'reason': 'missing', 'raw_serial': serial,
                  'date_system': raw['date_system']}
        if serial is None:
            return result
        n = Decimal(serial)
        if n < 0 or n != n.to_integral_value() or n > 3000000:
            raise ValueError('Approval date requires a bounded whole-day serial')
        if raw['date_system'] == '1900' and n <= 366:
            # Project policy: all 1900 dates, including fictitious serial 60,
            # remain null. Never silently turn the Excel leap bug into a date.
            result['reason'] = '1900_placeholder'
            return result
        epoch = date(1904, 1, 1) if raw['date_system'] == '1904' else date(1899, 12, 30)
        try:
            converted = epoch + timedelta(days=int(n))
        except (OverflowError, ValueError):
            raise ValueError('Approval date exceeds supported calendar') from None
        result.update(date=converted.isoformat(), reason=None)
        return result

    rows = []
    for r in source_rows:
        if r['row'] <= header:
            continue
        cells = {c['reference'].rstrip('0123456789'): c for c in r['cells']}
        if all(blank(c) for c in cells.values()):
            continue
        if len(rows) >= MAX_COST_ROWS:
            raise ValueError('Too many cost rows')
        fields = {}
        for col in 'ABCDE':
            c = cells.get(col)
            if blank(c):
                fields[col] = None
            elif c['text'] is None:
                raise ValueError('Expected text identifier/detail cell')
            else:
                fields[col] = c['text']
        if fields['A'] is None:
            raise ValueError('Missing INR')
        rows.append({'row': r['row'], 'inr': fields['A'], 'text_fields': fields,
                     'approved_for_energization': approval(cells.get('F')),
                     'costs': {col: number(cells.get(col)) for col in 'GHI'},
                     'cells': r['cells']})
    return {'sha256': raw['sha256'], 'container': raw['container'],
            'sheet': raw['sheets'][1]['name'], 'header_row': header,
            'columns': list(COST_COLUMNS), 'date_system': raw['date_system'],
            'styles': raw['styles'], 'report_info': raw['sheets'][0],
            'reporting_month': None, 'reporting_month_reason': 'requires catalog provenance',
            'total_rows': len(rows), 'rows': rows[:limit], 'returned_rows': min(len(rows), limit),
            'truncated': len(rows) > limit,
            'scope': 'observed_cost_layout; currency,finality,submission dates and operation unknown'}
