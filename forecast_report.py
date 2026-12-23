"""Pure bounded decoder for the observed public intra-hour wind/solar forecast CSV schema."""
import csv
import hashlib
import io
import re
import stat
import zipfile
from datetime import datetime
from decimal import Decimal
from pathlib import PurePosixPath

MAX_DOWNLOAD = 2_000_000
MAX_CSV = 1_000_000
MAX_ROWS = 1000
COLUMNS = ('IntervalEnding', 'Region', 'Value', 'Model', 'InUseFlag', 'DSTFlag')
NUMBER = re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]+)?\Z')
STAMP = re.compile(r'[0-9]{2}/[0-9]{2}/[0-9]{4} [0-9]{2}:[0-9]{2}\Z')


def parse_forecast(content: bytes, limit: int = 100) -> dict:
    """Validate all rows, preserving numeric/time lexemes and source hashes.

    No networking, extraction, timezone conversion, model selection or aggregation.
    Every region/model row and both flags remain separate. Source order and
    duplicates are preserved; forecasts are not realized outcomes.
    """
    if type(limit) is not int or not 1 <= limit <= MAX_ROWS:
        raise ValueError('limit must be an integer in 1..1000')
    if not isinstance(content, bytes) or len(content) > MAX_DOWNLOAD:
        raise ValueError('Forecast input must be bytes, at most 2 MB')
    raw, member = content, None
    try:
        if content.startswith(b'PK'):
            with zipfile.ZipFile(io.BytesIO(content)) as archive:
                members = archive.infolist()
                if len(members) != 1:
                    raise ValueError('Expected exactly one CSV archive member')
                info = members[0]
                path = PurePosixPath(info.filename)
                if (info.is_dir() or not info.filename.isascii()
                    or path.is_absolute() or '..' in path.parts
                    or '\\' in info.filename or ':' in info.filename
                    or path.suffix.lower() != '.csv'
                    or stat.S_ISLNK(info.external_attr >> 16)
                    or info.flag_bits & 1
                    or info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)):
                    raise ValueError('Unsupported or unsafe CSV member')
                if info.file_size > MAX_CSV:
                    raise ValueError('Expanded forecast CSV exceeds 1 MB')
                with archive.open(info) as stream:
                    raw = stream.read(MAX_CSV + 1)
                member = info.filename
        if len(raw) > MAX_CSV:
            raise ValueError('Forecast CSV exceeds 1 MB')
        text = raw.decode('utf-8-sig')
        if '\0' in text:
            raise ValueError('NUL in forecast CSV')
        reader = csv.reader(io.StringIO(text, newline=''), strict=True)
        if next(reader, None) != list(COLUMNS):
            raise ValueError('Unexpected intra-hour forecast CSV schema')
        rows, count = [], 0
        for row in reader:
            if not row:
                continue
            count += 1
            if count > MAX_ROWS:
                raise ValueError('Forecast CSV exceeds 1000 rows')
            if len(row) != len(COLUMNS) or any(len(v) > 1024 for v in row):
                raise ValueError('Invalid CSV row width or field size')
            if not STAMP.fullmatch(row[0]):
                raise ValueError('Invalid interval-ending timestamp')
            datetime.strptime(row[0], '%m/%d/%Y %H:%M')
            if not row[1].strip() or not row[3].strip():
                raise ValueError('Empty forecast Region or Model')
            if row[4] not in ('Y', 'N') or row[5] not in ('Y', 'N'):
                raise ValueError('Invalid InUseFlag or DSTFlag')
            value = row[2]
            if len(value) > 128 or not NUMBER.fullmatch(value) or not Decimal(value).is_finite():
                raise ValueError('Invalid forecast numeric lexeme')
            if count <= limit:
                rows.append(dict(zip(COLUMNS, row)))
        if count == 0:
            raise ValueError('Forecast CSV contains no data rows')
    except (zipfile.BadZipFile, UnicodeError, csv.Error, RuntimeError, NotImplementedError,
            OverflowError, ArithmeticError) as exc:
        raise ValueError('Invalid forecast CSV/ZIP input') from exc
    return {'columns': list(COLUMNS), 'rows': rows, 'total_rows': count,
            'returned_rows': len(rows), 'truncated': count > limit,
            'sha256': hashlib.sha256(content).hexdigest(),
            'csv_sha256': hashlib.sha256(raw).hexdigest(), 'archive_member': member,
            'measurement_timezone_conversion': None,
            'scope': 'Forecast interval,region,model,value and flags are unchanged. '
                     'No model selection,aggregation,UTC,unit,performance or realized-outcome inference.'}
