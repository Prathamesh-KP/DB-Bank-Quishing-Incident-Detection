"""Offline QR payload inspection. No network requests are made."""
import ipaddress
import re
from email import policy
from email.parser import BytesParser
from html.parser import HTMLParser
from urllib.parse import urlsplit

import cv2
import numpy as np

URL_RE = re.compile(r'https?://[^\s<>"\'\x00-\x20]+', re.I)


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.urls = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name.lower() in ('href', 'src') and value and value.lower().startswith(('http://', 'https://')):
                self.urls.append(value)


def extract_email(data):
    """Extract URL text, HTML links, and QR image attachments without fetching anything."""
    message = BytesParser(policy=policy.default).parsebytes(data)
    found = []
    for part in message.walk():
        if part.is_multipart():
            continue
        kind = part.get_content_type()
        raw = part.get_payload(decode=True) or b''
        if kind in ('text/plain', 'text/html'):
            try:
                body = raw.decode(part.get_content_charset() or 'utf-8', errors='replace')
            except LookupError:
                body = raw.decode('utf-8', errors='replace')
            found.extend(('Email URL', match.rstrip('.,;:)')) for match in URL_RE.findall(body))
            if kind == 'text/html':
                parser = LinkParser(); parser.feed(body)
                found.extend(('Email URL', url) for url in parser.urls)
        elif kind in ('image/png', 'image/jpeg', 'image/webp') and raw:
            try:
                found.append(('Email QR', decode_qr(raw)))
            except (ValueError, cv2.error):
                pass
    unique = []
    for source, url in found:
        if url not in [item[1] for item in unique]:
            unique.append((source, url))
    if len(unique) > 30:
        raise ValueError('Email contains more than 30 distinct URLs; submit a smaller sample.')
    if not unique:
        raise ValueError('No HTTP(S) URLs or readable QR attachments found in the email.')
    return unique


def decode_qr(data):
    if not data:
        raise ValueError('Please upload a valid image.')
    image = cv2.imdecode(np.frombuffer(data, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError('Please upload a valid image.')
    if image.shape[0] * image.shape[1] > 16_000_000:
        raise ValueError('Image is too large; use an image below 16 megapixels.')
    payload, _, _ = cv2.QRCodeDetector().detectAndDecode(image)
    if not payload:
        raise ValueError('No readable QR code was found in the image.')
    return payload


def inspect_payload(payload):
    payload = payload.strip()
    if not payload or len(payload) > 2048 or any(ord(c) < 32 for c in payload):
        raise ValueError('Enter a valid URL or QR payload of at most 2048 characters.')
    try:
        parsed = urlsplit(payload)
        hostname = parsed.hostname
        _ = parsed.port
    except ValueError as exc:
        raise ValueError('Enter a well-formed HTTP or HTTPS URL.') from exc
    if parsed.scheme.lower() not in ('http', 'https') or not hostname:
        raise ValueError('The QR payload must contain an HTTP or HTTPS URL.')
    host = hostname.lower()
    score, reasons = 0, []
    def add(points, reason):
        nonlocal score
        score += points
        reasons.append(reason)
    if parsed.scheme.lower() == 'http': add(15, 'Unencrypted HTTP link')
    if parsed.username or parsed.password: add(30, 'URL contains user-info before the host')
    try:
        ipaddress.ip_address(host)
        add(25, 'Destination uses a numeric IP address')
    except ValueError:
        pass
    if host.startswith('xn--') or '.xn--' in host: add(20, 'Internationalized domain requires closer review')
    if len(host) > 60 or host.count('.') >= 4: add(15, 'Long or deeply nested hostname')
    if re.search(r'(verify|security|login|account|urgent)', host): add(10, 'Sensitive or urgent wording in hostname')
    return score, reasons or ['No configured structural warning matched']
