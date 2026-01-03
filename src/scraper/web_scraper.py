"""Web scraping module for GraphRAG."""
import asyncio
import time
from typing import List, Set, Optional, Dict, Any
from urllib.parse import urljoin, urlparse
import hashlib

import requests
from bs4 import BeautifulSoup
import aiohttp
from loguru import logger

from src.models.schemas import WebPage, Document, DocumentType
from config import settings


class WebScraper:
    """Web scraper for collecting data from websites."""

    def __init__(
        self,
        max_depth: int = None,
        max_pages: int = None,
        delay: float = None,
        user_agent: str = None,
    ):
        """Initialize web scraper."""
        self.max_depth = max_depth or settings.scraping_max_depth
        self.max_pages = max_pages or settings.scraping_max_pages
        self.delay = delay or settings.scraping_delay
        self.user_agent = user_agent or settings.user_agent

        self.visited_urls: Set[str] = set()
        self.scraped_pages: List[WebPage] = []

        self.headers = {"User-Agent": self.user_agent}

        logger.info(f"Web scraper initialized (max_depth={self.max_depth}, max_pages={self.max_pages})")

    def _is_valid_url(self, url: str, base_domain: Optional[str] = None) -> bool:
        """Check if URL is valid and should be scraped."""
        try:
            parsed = urlparse(url)

            # Check if URL has a valid scheme
            if parsed.scheme not in ["http", "https"]:
                return False

            # Check if we should stay on the same domain
            if base_domain and parsed.netloc != base_domain:
                return False

            # Skip common non-content URLs
            skip_extensions = {".pdf", ".jpg", ".jpeg", ".png", ".gif", ".zip", ".exe", ".mp4", ".mp3"}
            if any(url.lower().endswith(ext) for ext in skip_extensions):
                return False

            return True
        except Exception:
            return False

    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract all links from a page."""
        links = []

        for link in soup.find_all("a", href=True):
            href = link["href"]
            absolute_url = urljoin(base_url, href)

            # Remove fragment
            absolute_url = absolute_url.split("#")[0]

            if self._is_valid_url(absolute_url):
                links.append(absolute_url)

        return list(set(links))

    def _clean_text(self, soup: BeautifulSoup) -> str:
        """Extract and clean text from HTML."""
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()

        # Get text
        text = soup.get_text(separator="\n", strip=True)

        # Clean up whitespace
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        text = "\n".join(lines)

        return text

    def scrape_page(self, url: str) -> Optional[WebPage]:
        """Scrape a single web page."""
        try:
            logger.debug(f"Scraping: {url}")

            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, "html.parser")

            # Extract title
            title_tag = soup.find("title")
            title = title_tag.get_text().strip() if title_tag else url

            # Extract content
            content = self._clean_text(soup)

            # Extract links
            links = self._extract_links(soup, url)

            # Extract metadata
            metadata = {
                "status_code": response.status_code,
                "content_type": response.headers.get("Content-Type", ""),
                "url": url,
            }

            # Extract meta description
            meta_desc = soup.find("meta", attrs={"name": "description"})
            if meta_desc and meta_desc.get("content"):
                metadata["description"] = meta_desc["content"]

            page = WebPage(url=url, title=title, content=content, links=links, metadata=metadata)

            self.visited_urls.add(url)
            self.scraped_pages.append(page)

            time.sleep(self.delay)

            return page

        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return None

    def scrape_recursive(
        self, start_url: str, same_domain_only: bool = True, current_depth: int = 0
    ) -> List[WebPage]:
        """Recursively scrape pages starting from a URL."""
        if current_depth >= self.max_depth or len(self.visited_urls) >= self.max_pages:
            return self.scraped_pages

        if start_url in self.visited_urls:
            return self.scraped_pages

        # Get base domain
        base_domain = urlparse(start_url).netloc if same_domain_only else None

        # Scrape current page
        page = self.scrape_page(start_url)

        if not page:
            return self.scraped_pages

        # Recursively scrape linked pages
        for link in page.links:
            if len(self.visited_urls) >= self.max_pages:
                break

            if link in self.visited_urls:
                continue

            if base_domain and urlparse(link).netloc != base_domain:
                continue

            self.scrape_recursive(link, same_domain_only=same_domain_only, current_depth=current_depth + 1)

        return self.scraped_pages

    async def scrape_page_async(self, session: aiohttp.ClientSession, url: str) -> Optional[WebPage]:
        """Scrape a page asynchronously."""
        try:
            async with session.get(url, headers=self.headers, timeout=10) as response:
                if response.status != 200:
                    logger.warning(f"Failed to fetch {url}: {response.status}")
                    return None

                html = await response.text()
                soup = BeautifulSoup(html, "html.parser")

                # Extract data
                title_tag = soup.find("title")
                title = title_tag.get_text().strip() if title_tag else url

                content = self._clean_text(soup)
                links = self._extract_links(soup, url)

                metadata = {
                    "status_code": response.status,
                    "content_type": response.headers.get("Content-Type", ""),
                    "url": url,
                }

                page = WebPage(url=url, title=title, content=content, links=links, metadata=metadata)

                self.visited_urls.add(url)
                await asyncio.sleep(self.delay)

                return page

        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return None

    async def scrape_urls_async(self, urls: List[str]) -> List[WebPage]:
        """Scrape multiple URLs asynchronously."""
        async with aiohttp.ClientSession() as session:
            tasks = [self.scrape_page_async(session, url) for url in urls if url not in self.visited_urls]
            results = await asyncio.gather(*tasks)
            pages = [page for page in results if page is not None]
            self.scraped_pages.extend(pages)
            return pages

    def scrape_sitemap(self, sitemap_url: str) -> List[WebPage]:
        """Scrape all URLs from a sitemap."""
        try:
            response = requests.get(sitemap_url, headers=self.headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, "xml")
            urls = [loc.text for loc in soup.find_all("loc")]

            logger.info(f"Found {len(urls)} URLs in sitemap")

            # Limit to max_pages
            urls = urls[: self.max_pages]

            # Scrape all URLs asynchronously
            pages = asyncio.run(self.scrape_urls_async(urls))

            return pages

        except Exception as e:
            logger.error(f"Error scraping sitemap {sitemap_url}: {e}")
            return []

    def convert_to_documents(self) -> List[Document]:
        """Convert scraped pages to Document objects."""
        documents = []

        for page in self.scraped_pages:
            doc_id = hashlib.md5(page.url.encode()).hexdigest()

            metadata = page.metadata.copy()
            metadata["links"] = page.links[:10]  # Store first 10 links

            doc = Document(
                id=doc_id,
                title=page.title,
                content=page.content,
                doc_type=DocumentType.WEB,
                source=page.url,
                metadata=metadata,
            )
            documents.append(doc)

        logger.info(f"Converted {len(documents)} web pages to documents")
        return documents

    def reset(self):
        """Reset scraper state."""
        self.visited_urls.clear()
        self.scraped_pages.clear()
        logger.info("Scraper state reset")
