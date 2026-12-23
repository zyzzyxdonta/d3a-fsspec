"""Parsing and validation of Metalink documents (RFC 5854)."""

import xml.etree.ElementTree as ET
from dataclasses import dataclass

METALINK_NAMESPACE = "urn:ietf:params:xml:ns:metalink"
METALINK_MIME_TYPE = "application/metalink4+xml"


@dataclass
class MetalinkFile:
    """A file entry in a Metalink document."""

    name: str
    urls: list[str]


@dataclass
class MetalinkDocument:
    """Representation of a Metalink document."""

    files: list[MetalinkFile]


def _validate_file_path(path):
    """Validate the path of a file entry.

    See: RFC 5854 §4.1.2.1.
    """
    segments = path.split("/")
    for forbidden_segment in ["", ".", ".."]:
        if forbidden_segment in segments:
            raise ValueError(f"Illegal file path '{path}'")


def parse_metalink_document(xml_content):
    """Parse a Metalink document into a ``MetalinkDocument``."""
    root_xml = ET.fromstring(xml_content)
    ns = {"ml": METALINK_NAMESPACE}

    if root_xml.tag != f"{{{METALINK_NAMESPACE}}}metalink":
        raise ValueError("Not a Metalink file")

    file_entries = root_xml.findall("ml:file", namespaces=ns)
    if not file_entries:
        raise ValueError("No <file> entries found in Metalink file")

    files = []
    for elem in file_entries:
        name = elem.attrib.get("name")
        if name is None:
            raise ValueError("No name attribute on <file>")
        _validate_file_path(name)
        url_entries = elem.findall("ml:url", namespaces=ns)
        if not url_entries:
            # TODO: ``ml:metaurl`` is allowed instead of ``ml:url``. Unlikely in D3A.
            raise ValueError("No <url> entries found in <file>")
        urls = [url.text for url in url_entries]
        files.append(MetalinkFile(name=name, urls=urls))

    return MetalinkDocument(files=files)
