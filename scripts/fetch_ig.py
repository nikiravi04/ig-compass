"""
Pre-processes a FHIR IG into structured markdown files for the decision register.

Usage:
    python scripts/fetch_ig.py us-core
    python scripts/fetch_ig.py davinci-pas

Downloads the IG package from its published URL, extracts the narrative sections
most relevant to product decisions, and saves them to ig_content/{ig_id}/.

Run this once per IG. Re-run to update when a new version is published.
"""

import sys
import pathlib
import re
import requests
from bs4 import BeautifulSoup

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from src.ig_catalog import IG_CATALOG

IG_CONTENT_DIR = pathlib.Path(__file__).parent.parent / "ig_content"

# Sections to extract from each IG — ordered by relevance to product decisions
TARGET_SECTIONS = {
    "must_support.md": [
        "must support", "mustsupport", "must-support",
    ],
    "capability_statements.md": [
        "capability statement", "capabilitystatement", "conformance requirements",
    ],
    "profiles_narrative.md": [
        "profiles and extensions", "profile", "overview", "introduction",
    ],
    "conformance_requirements.md": [
        "conformance", "shall", "should", "requirements",
    ],
}


def fetch_ig_pages(base_url: str) -> dict[str, str]:
    """
    Fetch the main IG page and discover linked sub-pages.
    Returns a dict of {page_url: html_content}.
    """
    print(f"  Fetching index: {base_url}")
    resp = requests.get(base_url, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    pages = {base_url: resp.text}

    # Find nav links pointing to IG sub-pages (same domain)
    base_domain = "/".join(base_url.split("/")[:3])
    base_path = base_url.rstrip("/")

    for link in soup.find_all("a", href=True):
        href = link["href"]
        if href.startswith("http") and base_domain in href:
            full_url = href
        elif href.startswith("/"):
            full_url = base_domain + href
        elif not href.startswith("#") and href.endswith(".html"):
            full_url = base_path + "/" + href
        else:
            continue

        if full_url not in pages and base_domain in full_url:
            pages[full_url] = None  # Mark for fetching

    # Fetch discovered pages (limit to avoid hammering servers)
    fetched = 0
    for url in list(pages.keys()):
        if pages[url] is None and fetched < 30:
            try:
                r = requests.get(url, timeout=15)
                if r.status_code == 200:
                    pages[url] = r.text
                    fetched += 1
            except Exception:
                pass

    return {k: v for k, v in pages.items() if v}


def html_to_markdown(html: str) -> str:
    """Extract main content from an IG HTML page as clean text."""
    soup = BeautifulSoup(html, "html.parser")

    # Remove nav, header, footer, scripts
    for tag in soup(["nav", "header", "footer", "script", "style", "aside"]):
        tag.decompose()

    # Try to find the main content area
    main = (
        soup.find("div", {"id": "segment-content"})
        or soup.find("main")
        or soup.find("div", class_=re.compile(r"content|main"))
        or soup.body
    )

    if not main:
        return ""

    # Convert to clean text preserving some structure
    lines = []
    for elem in main.find_all(["h1", "h2", "h3", "h4", "p", "li", "td", "th"]):
        text = elem.get_text(separator=" ", strip=True)
        if not text:
            continue
        if elem.name in ("h1", "h2"):
            lines.append(f"\n## {text}\n")
        elif elem.name in ("h3", "h4"):
            lines.append(f"\n### {text}\n")
        elif elem.name == "li":
            lines.append(f"- {text}")
        else:
            lines.append(text)

    return "\n".join(lines)


def classify_content(markdown: str) -> dict[str, list[str]]:
    """
    Split markdown content into sections by keyword relevance.
    Returns a dict mapping output filename → relevant paragraphs.
    """
    paragraphs = [p.strip() for p in markdown.split("\n\n") if p.strip()]
    classified: dict[str, list[str]] = {k: [] for k in TARGET_SECTIONS}

    for para in paragraphs:
        para_lower = para.lower()
        matched = False
        for filename, keywords in TARGET_SECTIONS.items():
            if any(kw in para_lower for kw in keywords):
                classified[filename].append(para)
                matched = True
                break
        if not matched:
            # Default to profiles narrative
            classified["profiles_narrative.md"].append(para)

    return classified


def process_ig(ig_id: str) -> None:
    if ig_id not in IG_CATALOG:
        print(f"Error: '{ig_id}' not found in IG catalog. Available IDs:")
        for k in IG_CATALOG:
            print(f"  {k}")
        sys.exit(1)

    ig = IG_CATALOG[ig_id]
    output_dir = IG_CONTENT_DIR / ig_id
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"\nProcessing: {ig['name']} v{ig['version']}")
    print(f"Source: {ig['url']}")

    pages = fetch_ig_pages(ig["url"])
    print(f"  Fetched {len(pages)} pages")

    # Combine all page content
    all_markdown = "\n\n".join(
        html_to_markdown(html) for html in pages.values() if html
    )

    classified = classify_content(all_markdown)

    written = 0
    for filename, paragraphs in classified.items():
        if paragraphs:
            content = "\n\n".join(paragraphs)
            (output_dir / filename).write_text(content)
            written += 1
            print(f"  Wrote {filename} ({len(paragraphs)} paragraphs)")

    print(f"\n✓ Done — {written} section files saved to ig_content/{ig_id}/")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/fetch_ig.py <ig_id>")
        print("Available IGs:", ", ".join(IG_CATALOG.keys()))
        sys.exit(1)

    process_ig(sys.argv[1])
