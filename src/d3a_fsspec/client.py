from urllib.parse import urlparse

import requests

from d3a_fsspec.metalink import METALINK_MIME_TYPE

CONTENT_NEGOTIATION_HEADERS = {"Accept": METALINK_MIME_TYPE}


def resolve_identifier(identifier):
    url = f"https://hdl.handle.net/{identifier}"
    if identifier.startswith("10."):
        url = f"https://doi.org/{identifier}"

    # if identifier is already a URL, other options need not be checked
    parsed_url = urlparse(identifier)
    if all([parsed_url.scheme, parsed_url.netloc, parsed_url.path]):
        url = identifier

    if requests.head(url, allow_redirects=True, headers=CONTENT_NEGOTIATION_HEADERS).ok:
        return url

    return None


def get_metalink_file_content(url):
    # TODO: is this good or do we need another step to prepare and possibly
    # parameterize the URL?
    response = requests.get(url, headers=CONTENT_NEGOTIATION_HEADERS)
    response.raise_for_status()

    # check if returned document is a metalink doc
    if METALINK_MIME_TYPE not in response.headers.get("Content-Type", ""):
        raise ValueError("No Metalink available")

    return response.text


def get_file_size(url):
    resp = requests.head(url, allow_redirects=True)
    resp.raise_for_status()
    return int(resp.headers.get("Content-Length", 0))


def download_file(url, destination):
    resp = requests.get(url)
    resp.raise_for_status()
    with open(destination, "wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            f.write(chunk)
