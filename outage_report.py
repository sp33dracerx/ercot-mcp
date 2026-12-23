"""Bounded reader for public NP3-233-CD Outage Scheduler CSV files."""
import csv
import hashlib
import io
import zipfile
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import PurePosixPath

MAX_DOWNLOAD = 2_000_000
MAX_CSV = 8_000_000
MAX_ROWS = 50_000
COLUMNS = ('Date', 'HourEnding',
           'TotalResourceMWZoneSouth', 'TotalResourceMWZoneNorth',
           'TotalResourceMWZoneWest', 'TotalResourceMWZoneHouston',
           'TotalIRRMWZoneSouth', 'TotalIRRMWZoneNorth',
           'TotalIRRMWZoneWest', 'TotalIRRMWZoneHouston',
           'TotalNewEquipResourceMWZoneSouth', 'TotalNewEquipResourceMWZoneNorth',
           'TotalNewEquipResourceMWZoneWest', 'TotalNewEquipResourceMWZoneHouston')


def parse_outages(content: bytes, limit: int) -> dict:
    """Validate every row; return unchanged strings without a fixed horizon assumption."""
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 1000:
        raise ValueError('limit must be an integer 1..1000')
    if len(content) > MAX_DOWNLOAD:
        raise ValueError('Outage download exceeds 2 MB')
    member = None
    raw = content
    try:
        if content.startswith(b'PK'):
            with zipfile.ZipFile(io.BytesIO(content)) as archive:
                members = archive.infolist()
                if len(members) != 1:
                    raise ValueError('Expected exactly one CSV archive member')
                info = members[0]
                path = PurePosixPath(info.filename)
                if (info.is_dir() or path.is_absolute() or '..' in path.parts
                    or '\\' in info.filename or ':' in info.filename or path.suffix.lower() != '.csv'
                    or info.flag_bits & 1 or info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)):
                    raise ValueError('Unsupported or unsafe archive member')
                if info.file_size > MAX_CSV:
                    raise ValueError('Decompressed CSV exceeds 8 MB')
                with archive.open(info) as stream:
                    raw = stream.read(MAX_CSV + 1)
                member = info.filename
        if len(raw) > MAX_CSV:
            raise ValueError('Decompressed CSV exceeds 8 MB')
        reader = csv.reader(io.StringIO(raw.decode('utf-8-sig'), newline=''), strict=True)
        if next(reader, None) != list(COLUMNS):
            raise ValueError('Unexpected resource-outage CSV schema')
        rows = []
        count = 0
        for row in reader:
            if not row:
                continue
            count += 1
            if count > MAX_ROWS:
                raise ValueError('Outage CSV exceeds 50000 rows')
            if len(row) != len(COLUMNS) or any(len(v) > 128 for v in row):
                raise ValueError('Invalid CSV row width or field size')
            datetime.strptime(row[0], '%m/%d/%Y')
            if not row[1].isascii() or not row[1].isdigit() or not 1 <= int(row[1]) <= 24:
                raise ValueError('Invalid hour ending')
            if any(not Decimal(value).is_finite() for value in row[2:]):
                raise ValueError('Invalid outage capacity')
            if count <= limit:
                rows.append(dict(zip(COLUMNS, row)))
        if count == 0:
            raise ValueError('Outage CSV contains no rows')
        return {'columns': list(COLUMNS), 'rows': rows, 'total_rows': count,
                'returned_rows': len(rows), 'truncated': count > len(rows),
                'archive_member': member, 'csv_sha256': hashlib.sha256(raw).hexdigest(),
                'capacity_units': 'MW', 'time_fields': ['Date', 'HourEnding']}
    except (zipfile.BadZipFile, UnicodeError, csv.Error, InvalidOperation, OverflowError):
        raise ValueError('Invalid or unsupported outage file') from None
