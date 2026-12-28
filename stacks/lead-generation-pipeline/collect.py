"""Reads company websites politely: robots.txt is always followed, and a site that refuses is left alone."""

import datetime
import ipaddress
import os
import re
import socket
from urllib.parse import urlparse

import scrapy
from scrapy.crawler import CrawlerProcess
from scrapy.downloadermiddlewares.robotstxt import RobotsTxtMiddleware
from scrapy.exceptions import IgnoreRequest

USEFUL = re.compile(r"about|contact|order|product|service|shop|location|find|team|impressum|legal", re.I)
GENERAL = {"info", "hello", "hi", "contact", "office", "sales", "mail", "email", "enquiries", "inquiries", "enquiry", "orders", "shop", "team", "support"}
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
NO_ADS = re.compile(r"(no|not|without|don.?t|keine|never)\b[^.!?\n]{0,80}\b(unsolicited|marketing|advertis\w*|sales (?:e-?mails?|calls?|messages?|pitch\w*)|spam|werbung)"
                    r"|(unsolicited|marketing|advertis\w*|spam)\b[^.!?\n]{0,60}\b(not (?:welcome|accepted|wanted|permitted|allowed)|prohibited|forbidden|will be (?:ignored|deleted))", re.I)
NOT_COUNTRIES = {"io", "ai", "co", "me", "tv", "fm", "cc", "eu"}  # two-letter endings that companies everywhere use
REFUSED = {401, 403, 407, 429, 451, 503}


def host(url: str) -> str:
    return (urlparse(url).hostname or "").lower().removeprefix("www.")


def wrong_ending(domain: str, countries: list[str]) -> bool:
    """A national address such as .de, for a country that isn't allowed."""
    ending = domain.rsplit(".", 1)[-1]
    return len(ending) == 2 and ending not in NOT_COUNTRIES and {"uk": "GB"}.get(ending, ending.upper()) not in countries


class StayOnSite:
    """Never follow a site to another company, or a listed link into your own network."""

    def process_request(self, request):
        if host(request.url) != request.meta.get("site", host(request.url)):
            raise IgnoreRequest("sends visitors to another site")
        if os.environ.get("ALLOW_PRIVATE_SITES") == "only-for-the-trial":
            return
        try:
            found = {entry[4][0] for entry in socket.getaddrinfo(urlparse(request.url).hostname, None)}
        except OSError:
            raise IgnoreRequest("no such address") from None
        if not all(ipaddress.ip_address(ip.split("%")[0]).is_global for ip in found):
            raise IgnoreRequest("private address")


class StrictRobots(RobotsTxtMiddleware):
    """Scrapy treats a robots.txt that can't be read as permission. Here it means no."""

    async def _parse_robots(self, response, netloc, request):
        if response.status >= 500 or response.status in REFUSED:
            response = response.replace(status=200, body=b"User-agent: *\nDisallow: /")
        elif response.status >= 400:  # there are no rules
            response = response.replace(status=200, body=b"")
        await super()._parse_robots(response, netloc, request)

    def process_request_2(self, rp, request):
        if rp is None:
            raise IgnoreRequest("robots.txt could not be read")
        super().process_request_2(rp, request)
        wait = getattr(rp, "rp", None) and rp.rp.crawl_delay(self.crawler.settings["USER_AGENT"])
        if wait and wait > self.crawler.settings.getfloat("DOWNLOAD_DELAY"):
            raise IgnoreRequest(f"robots.txt asks for {wait:g} seconds between pages")


class Companies(scrapy.Spider):
    name = "companies"

    def __init__(self, settings_: dict, seen: dict, result: dict, **kw):
        super().__init__(**kw)
        self.s, self.seen, self.result = settings_, seen, result

    async def start(self):
        for source in self.s["sources"]:
            yield scrapy.Request(source["url"], self.directory, errback=self.failed, cb_kwargs={"country": source["country"]}, meta={"site": host(source["url"])})

    def skip(self, domain: str, reason: str) -> None:
        self.result["skipped"].setdefault(domain, reason)

    def failed(self, failure):
        domain = failure.request.meta["site"]
        if domain not in self.result["companies"]:
            return self.skip(domain, str(failure.value)[:120] or failure.type.__name__)
        return self.next_page(**failure.request.cb_kwargs)  # a single forbidden page isn't the whole site

    def next_page(self, country: str, rest: list[str], first: bool = False):
        """One page at a time, so nothing is waiting when a site refuses."""
        if rest:
            yield scrapy.Request(rest[0], self.page, errback=self.failed, cb_kwargs={"country": country, "rest": rest[1:]}, meta={"site": host(rest[0])})

    def directory(self, response, country: str):
        if response.status != 200:
            return self.skip(response.meta["site"], f"answered {response.status}")
        for link in response.css("a::attr(href)").getall():
            url = response.urljoin(link.strip())
            domain = host(url)
            if not url.startswith("http") or not domain or domain == host(response.url) or domain in self.seen or domain in self.result["found"]:
                continue
            if country not in self.s["countries"] or wrong_ending(domain, self.s["countries"]):
                self.skip(domain, "country not allowed")
                continue
            if len(self.result["found"]) >= self.s["max_companies"]:
                return
            self.result["found"].append(domain)
            yield scrapy.Request(f"{urlparse(url).scheme}://{urlparse(url).netloc}/", self.page, errback=self.failed,
                                 cb_kwargs={"country": country, "rest": [], "first": True}, meta={"site": domain})

    def page(self, response, country: str, rest: list[str], first: bool = False):
        domain = response.meta["site"]
        if response.status in REFUSED:
            self.result["companies"].pop(domain, None)
            return self.skip(domain, f"refused with {response.status}")
        if response.status != 200 or not isinstance(response, scrapy.http.HtmlResponse):
            return self.skip(domain, f"answered {response.status}") if first else self.next_page(country, rest)
        shown = response.xpath("//body//text()[not(ancestor::script or ancestor::style or ancestor::noscript or ancestor::template or ancestor::*[@hidden]"
                               " or ancestor::*[contains(translate(@style, ' ', ''), 'display:none')])]").getall()
        text = re.sub(r"\s*\n\s*", "\n", re.sub(r"[ \t\r\xa0]+", " ", "\n".join(shown))).strip()
        today = datetime.date.today().isoformat()
        company = self.result["companies"].setdefault(domain, {"domain": domain, "country": country, "pages": [], "contact": None, "no_ads": False})
        company["pages"].append({"url": response.url, "date": today, "text": text[:6000]})
        if NO_ADS.search(text):
            company["no_ads"], company["contact"] = True, None
        if not company["no_ads"] and not company["contact"]:
            links = [m.removeprefix("mailto:").split("?")[0] for m in response.xpath("//a[starts-with(@href, 'mailto:')]/@href").getall()]
            for address in [*links, *EMAIL.findall(text)]:
                name, _, where = address.lower().partition("@")
                if name in GENERAL and where == domain:
                    company["contact"] = {"email": address.lower(), "url": response.url, "date": today}
                    break
        if first:
            wanted = dict.fromkeys(response.urljoin(a.attrib["href"]).split("#")[0] for a in response.css("a[href]")
                                   if USEFUL.search(a.attrib["href"] + " " + " ".join(a.css("::text").getall())))
            inside = [u for u in wanted if u.startswith("http") and host(u) == domain and u != response.url]
            rest = inside[: self.s["pages_per_site"] - 1]
        return self.next_page(country, rest)


def collect(settings: dict, seen: dict) -> dict:
    result = {"found": [], "companies": {}, "skipped": {}}
    process = CrawlerProcess({
        "USER_AGENT": settings["user_agent"], "ROBOTSTXT_OBEY": True,
        "DOWNLOADER_MIDDLEWARES": {StayOnSite: 50, "scrapy.downloadermiddlewares.robotstxt.RobotsTxtMiddleware": None, StrictRobots: 100},
        "DOWNLOAD_DELAY": settings["seconds_between"], "CONCURRENT_REQUESTS": 8, "CONCURRENT_REQUESTS_PER_DOMAIN": 1, "RANDOMIZE_DOWNLOAD_DELAY": False,
        "DOWNLOAD_TIMEOUT": 20, "DOWNLOAD_MAXSIZE": 3_000_000, "RETRY_ENABLED": False, "COOKIES_ENABLED": False, "REDIRECT_MAX_TIMES": 3,
        "HTTPERROR_ALLOW_ALL": True, "TELNETCONSOLE_ENABLED": False, "LOG_LEVEL": "ERROR", "CLOSESPIDER_TIMEOUT": 1800})
    process.crawl(Companies, settings_=settings, seen=seen, result=result)
    process.start()
    for domain in result["found"]:
        if domain not in result["companies"]:
            result["skipped"].setdefault(domain, "nothing readable")
    return result
