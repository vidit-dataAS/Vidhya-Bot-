"""Web research automation — always live.

Performs a real web search to ground answers. The primary path is an HTTP
scrape of DuckDuckGo's HTML endpoint (no browser/driver needed); a Selenium
real-browser path is tried second. Both paths hit the live web. If every live
path fails, `search` raises `WebResearchError` — no canned results, ever.
"""
from __future__ import annotations

import time
from typing import Dict, List
from urllib.parse import parse_qs, unquote, urlparse

import httpx
from loguru import logger


class WebResearchError(RuntimeError):
    """Raised when live web research fails end-to-end."""

_DDG_HTML = "https://html.duckduckgo.com/html/"
_DDG_LITE = "https://lite.duckduckgo.com/lite/"
_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    )
}


def _clean_ddg_url(href: str) -> str:
    """DuckDuckGo wraps result links in a redirect (/l/?uddg=...); unwrap it."""
    if not href:
        return ""
    if href.startswith("//"):
        href = "https:" + href
    try:
        parsed = urlparse(href)
        if "duckduckgo.com" in parsed.netloc and parsed.path.startswith("/l/"):
            target = parse_qs(parsed.query).get("uddg", [""])[0]
            if target:
                return unquote(target)
    except Exception:
        pass
    return href


def _parse_html(html: str, max_results: int) -> List[Dict[str, str]]:
    from bs4 import BeautifulSoup  # type: ignore

    soup = BeautifulSoup(html, "html.parser")
    results: List[Dict[str, str]] = []
    for body in soup.select(".result__body")[:max_results]:
        link = body.select_one("a.result__a")
        snippet = body.select_one(".result__snippet")
        if not link:
            continue
        results.append(
            {
                "title": link.get_text(strip=True),
                "url": _clean_ddg_url(link.get("href", "")),
                "snippet": snippet.get_text(" ", strip=True) if snippet else "",
            }
        )
    return results


def _parse_lite(html: str, max_results: int) -> List[Dict[str, str]]:
    """Parse the simpler lite.duckduckgo.com table layout."""
    from bs4 import BeautifulSoup  # type: ignore

    soup = BeautifulSoup(html, "html.parser")
    results: List[Dict[str, str]] = []
    for a in soup.select("a.result-link")[:max_results]:
        results.append(
            {
                "title": a.get_text(strip=True),
                "url": _clean_ddg_url(a.get("href", "")),
                "snippet": "",
            }
        )
    return results


def _http_search(query: str, max_results: int = 4) -> List[Dict[str, str]]:
    """Scrape DuckDuckGo over plain HTTP, retrying and falling back to the lite
    endpoint — DuckDuckGo intermittently throttles the HTML endpoint."""
    with httpx.Client(timeout=15, headers=_HEADERS, follow_redirects=True) as client:
        for attempt in range(1, 4):
            try:
                r = client.post(_DDG_HTML, data={"q": query})
                r.raise_for_status()
                results = _parse_html(r.text, max_results)
                if results:
                    return results
            except Exception as exc:
                logger.debug(f"DDG html attempt {attempt} failed: {exc}")
            # Same live service, lighter endpoint — less aggressively throttled.
            try:
                r = client.post(_DDG_LITE, data={"q": query})
                r.raise_for_status()
                results = _parse_lite(r.text, max_results)
                if results:
                    return results
            except Exception as exc:
                logger.debug(f"DDG lite attempt {attempt} failed: {exc}")
            time.sleep(0.6 * attempt)
    return []


def _selenium_search(query: str, max_results: int = 4) -> List[Dict[str, str]]:
    """Live search via a real headless browser (Selenium + Chrome driver)."""
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By

    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    driver = webdriver.Chrome(options=opts)
    results: List[Dict[str, str]] = []
    try:
        driver.get(f"https://duckduckgo.com/html/?q={query}")
        items = driver.find_elements(By.CSS_SELECTOR, ".result__body")[:max_results]
        for it in items:
            try:
                a = it.find_element(By.CSS_SELECTOR, ".result__a")
                snippet = it.find_element(By.CSS_SELECTOR, ".result__snippet")
                results.append(
                    {
                        "title": a.text,
                        "url": _clean_ddg_url(a.get_attribute("href")),
                        "snippet": snippet.text,
                    }
                )
            except Exception:
                continue
    finally:
        driver.quit()
    return results


def search(query: str, max_results: int = 4) -> List[Dict[str, str]]:
    """Live web search returning [{title, url, snippet}, ...].

    Tries the HTTP scrape first, then a real headless browser. Both are live
    network paths. If neither can reach the web, raises WebResearchError so
    the caller surfaces a real failure instead of fabricating sources.
    """
    http_exc: Exception | None = None
    try:
        results = _http_search(query, max_results)
        if results:
            return results
    except Exception as exc:
        http_exc = exc
        logger.warning(f"HTTP web research failed ({exc}); trying Selenium.")
    try:
        return _selenium_search(query, max_results)
    except Exception as selenium_exc:
        raise WebResearchError(
            f"Live web research failed for '{query}'. "
            f"HTTP path: {http_exc or 'no results'}; browser path: {selenium_exc}"
        ) from selenium_exc
