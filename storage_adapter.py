"""Bounded official public storage PDF discovery; no PDF value extraction."""
from datetime import datetime, timezone
import hashlib
import json
import re
import httpx
from storage_report import inspect_storage_pdf, MAX_DOWNLOAD, LISTING_URL, REPORT_TYPE

MAX_LISTING = 1_000_000


async def get_storage_report(doc_id, catalog, transport=None):
    if not isinstance(doc_id, str) or (doc_id and re.fullmatch(r'[0-9]{1,20}', doc_id) is None):
        raise ValueError('doc_id must be bounded ASCII numeric; no arbitrary URLs')
    if not any(str(row.get('report_type_id')) == REPORT_TYPE
               and row.get('audience') == 'Public' and row.get('classification') == 'Public'
               for row in catalog):
        raise ValueError('Storage report requires Public audience and classification')

    async def fetch(http, url, cap):
        started = datetime.now(timezone.utc).isoformat()
        async with http.stream('GET', url) as response:
            response.raise_for_status()
            raw = bytearray()
            async for chunk in response.aiter_bytes():
                if len(raw) + len(chunk) > cap:
                    raise ValueError('Storage source exceeds byte limit')
                raw.extend(chunk)
        return bytes(raw), started, datetime.now(timezone.utc).isoformat()

    try:
        async with httpx.AsyncClient(timeout=20, follow_redirects=False, transport=transport) as http:
            listing, listing_started, listed = await fetch(http, LISTING_URL, MAX_LISTING)
            try:
                documents = json.loads(listing)['ListDocsByRptTypeRes']['DocumentList']
            except (ValueError, UnicodeError, KeyError, TypeError):
                raise ValueError('Unexpected storage listing schema') from None
            if not isinstance(documents, list) or len(documents) > 5000:
                raise ValueError('Unexpected storage listing population')
            eligible = []
            for item in documents:
                d = item.get('Document') if isinstance(item, dict) else None
                if not isinstance(d, dict):
                    continue
                ident = d.get('DocID')
                if (d.get('SecurityStatus') != 'P' or str(d.get('ReportTypeID')) != REPORT_TYPE
                        or str(d.get('Extension', '')).lower() != 'pdf'
                        or not isinstance(ident, str) or re.fullmatch(r'[0-9]{1,20}', ident) is None):
                    continue
                if not isinstance(d.get('PublishDate'), str):
                    raise ValueError('Storage publication date missing')
                try:
                    publication = datetime.fromisoformat(d['PublishDate'])
                    if publication.utcoffset() is None:
                        raise ValueError()
                except ValueError:
                    raise ValueError('Storage publication date requires timezone') from None
                eligible.append((publication, ident, d))
            # Compare instants, not timestamp strings with potentially different offsets.
            eligible.sort(key=lambda row: (row[0], row[1]), reverse=True)
            recent = eligible[:100]
            matches = [d for _, ident, d in recent if not doc_id or ident == doc_id]
            if not matches:
                raise ValueError('No matching recent Public storage PDF')
            document = matches[0]
            if sum(ident == document['DocID'] for _, ident, _ in eligible) != 1:
                raise ValueError('Duplicate storage document identifier')
            url = 'https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId=' + document['DocID']
            pdf, start, end = await fetch(http, url, MAX_DOWNLOAD)
    except httpx.HTTPStatusError as exc:
        raise ValueError(f'ERCOT storage HTTP {exc.response.status_code}; no report returned') from None
    except (httpx.HTTPError, ImportError):
        raise ValueError('Cannot download ERCOT storage report; no substitution') from None
    result = inspect_storage_pdf(pdf, document, catalog,
        listing_sha256=hashlib.sha256(listing).hexdigest(), listing_retrieved_at=listed,
        fetch_started_at=start, retrieved_at=end)
    result['catalog_fetch_started_at_utc'] = listing_started
    result['catalog_cached'] = False
    result['product_url'] = 'https://www.ercot.com/mp/data-products/data-product-details?id=NP4-765-ER'
    return result
