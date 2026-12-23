"""Validate provenance for a public storage PDF; never parse or execute it."""
from datetime import datetime
import hashlib
import re

MAX_DOWNLOAD = 2_000_000
REPORT_TYPE = '23794'
LISTING_URL = 'https://www.ercot.com/misapp/servlets/IceDocListJsonWS?reportTypeId=23794'


def inspect_storage_pdf(content, document, catalog, *, listing_sha256,
                        listing_retrieved_at, fetch_started_at, retrieved_at):
    """Return explicit unparsed provenance for original bytes and public metadata.

    The caller must enforce the stream cap before buffering, obtain the document
    from the bounded official listing and retain original bytes. This pure
    validator does not authenticate caller-supplied metadata or download data.
    """
    if not isinstance(content, bytes) or not 8 <= len(content) <= MAX_DOWNLOAD:
        raise ValueError('PDF bytes must be nonempty and at most 2 MB')
    if not content.startswith(b'%PDF-'):
        raise ValueError('Expected PDF signature; no content parsed')
    if not isinstance(document, dict) or not isinstance(catalog, list):
        raise ValueError('Expected document object and catalog list')
    if not any(isinstance(row, dict) and str(row.get('report_type_id')) == REPORT_TYPE
               and row.get('audience') == 'Public' and row.get('classification') == 'Public'
               for row in catalog):
        raise ValueError('Storage report must have Public audience and classification')
    ident = document.get('DocID')
    if not isinstance(ident, str) or re.fullmatch(r'[0-9]{1,20}', ident) is None:
        raise ValueError('DocID must be a bounded ASCII numeric string')
    if (document.get('SecurityStatus') != 'P'
            or str(document.get('ReportTypeID')) != REPORT_TYPE
            or str(document.get('Extension', '')).lower() != 'pdf'):
        raise ValueError('Expected Public storage PDF document')
    if not isinstance(listing_sha256, str) or re.fullmatch(r'[0-9a-f]{64}', listing_sha256) is None:
        raise ValueError('Expected original listing SHA-256')
    def timestamp(value, field):
        try:
            parsed = datetime.fromisoformat(value)
            if parsed.utcoffset() is None:
                raise ValueError()
            return parsed
        except (ValueError, TypeError):
            raise ValueError(field + ' must have a timezone') from None
    timestamp(document.get('PublishDate'), 'PublishDate')
    listed = timestamp(listing_retrieved_at, 'listing_retrieved_at')
    start = timestamp(fetch_started_at, 'fetch_started_at')
    end = timestamp(retrieved_at, 'retrieved_at')
    if listed > start or start > end:
        raise ValueError('Fetch times are out of order')
    # Copy selected source fields. Ignore supplied URLs and advisory file size.
    fields = ('DocID', 'SecurityStatus', 'ReportTypeID', 'Extension', 'PublishDate',
              'FriendlyName', 'ContentSize')
    metadata = {key: document.get(key) for key in fields}
    if any(value is not None and (type(value) not in (str, int)
           or isinstance(value, str) and len(value) > 512) for value in metadata.values()):
        raise ValueError('Unsupported or oversized metadata value')
    return {'source_url': 'https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId=' + ident,
            'document': metadata, 'published_at': document['PublishDate'],
            'catalog_source_url': LISTING_URL, 'catalog_sha256': listing_sha256,
            'catalog_retrieved_at_utc': listing_retrieved_at,
            'fetch_started_at_utc': fetch_started_at, 'retrieved_at_utc': retrieved_at,
            'sha256': hashlib.sha256(content).hexdigest(), 'bytes': len(content),
            'format': 'pdf', 'parse_status': 'unparsed', 'report_date': None,
            'measurement_at': None, 'units': None,
            'interpretation': 'Original PDF provenance only;signature is not structural PDF validation. '
                'No numeric values,report date,UTC measurement times or project commercial-operation '
                'status extracted. Caller-supplied metadata is not independently authenticated. '
                'ERCOT data/access terms apply separately from the code license.'}
