"""Bounded XLSX container preflight, not a cost-row parser or MCP tool.

Only the limited public cost-workbook profile is accepted. No files are written,
links followed, formulas evaluated, or cost/date semantics inferred. Limits bound
retained input and expanded bytes, not total process memory.
"""
import io
import stat
import zipfile
import zlib
import xml.etree.ElementTree as ET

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
