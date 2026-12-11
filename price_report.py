"""Bounded parser for public NP6-905-CD settlement-point price files."""
import csv
import io
import zipfile
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import PurePosixPath

MAX_DOWNLOAD = 2_000_000
MAX_CSV = 8_000_000
MAX_ROWS = 50_000
COLUMNS = ('DeliveryDate', 'DeliveryHour', 'DeliveryInterval', 'SettlementPointName',
           'SettlementPointType', 'SettlementPointPrice', 'DSTFlag')


def parse_prices(content: bytes, limit: int) -> dict:
    """Validate the complete bounded input, return at most limit unchanged rows."""
    if isinstance(limit, bool) or not 1 <= limit <= 1000:
        raise ValueError('limit must be 1..1000')
    if len(content) > MAX_DOWNLOAD:
        raise ValueError('Price download exceeds 2 MB')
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
        header = next(reader, None)
        if header != list(COLUMNS):
            raise ValueError('Unexpected settlement-price CSV schema')
        rows = []
        count = 0
        for row in reader:
            if not row:
                continue
            count += 1
            if count > MAX_ROWS:
                raise ValueError('Price CSV exceeds 50000 rows')
            if len(row) != len(COLUMNS) or any(len(v) > 1024 for v in row):
                raise ValueError('Invalid CSV row width or field size')
            datetime.strptime(row[0], '%m/%d/%Y')
            if not row[1].isdigit() or not 1 <= int(row[1]) <= 24:
                raise ValueError('Invalid delivery hour')
            if not row[2].isdigit() or not 1 <= int(row[2]) <= 4:
                raise ValueError('Invalid delivery interval')
            if not row[3] or not row[4] or row[6] not in ('Y', 'N'):
                raise ValueError('Missing point metadata or invalid DST flag')
            if len(row[5]) > 128 or not Decimal(row[5]).is_finite():
                raise ValueError('Invalid settlement price')
            if count <= limit:
                rows.append(dict(zip(COLUMNS, row)))
        if count == 0:
            raise ValueError('Price CSV contains no rows')
        return {'columns': list(COLUMNS), 'rows': rows, 'total_rows': count,
                'returned_rows': len(rows), 'truncated': count > len(rows), 'archive_member': member}
    except (zipfile.BadZipFile, UnicodeError, csv.Error, InvalidOperation, StopIteration, OverflowError) as exc:
        raise ValueError('Invalid or unsupported price file') from None
