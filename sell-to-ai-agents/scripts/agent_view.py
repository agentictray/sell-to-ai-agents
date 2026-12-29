#!/usr/bin/env python3
"""See a web page the way an AI shopping agent reads it.

Fetches the raw HTML (no JavaScript) as a browser and as AI agent user agents,
reads robots.txt for AI crawlers, and pulls the facts agents pick on: price,
stock, rating, reviews, returns, shipping, trust and discounts.

Usage:
    python3 agent_view.py URL [--checkout URL] [--json]
    python3 agent_view.py URL --html page.html [--robots robots.txt]   (offline)

Standard library only. Sends about ten requests per run.
"""
import argparse
import datetime
import gzip
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
import zlib
from html.parser import HTMLParser

BROWSER_UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
AGENT_UAS = {
    "ChatGPT-User": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; ChatGPT-User/1.0; +https://openai.com/bot",
    "OAI-SearchBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; OAI-SearchBot/1.0; +https://openai.com/searchbot",
    "Claude-User": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Claude-User/1.0; +Claude-User@anthropic.com)",
    "PerplexityBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)",
}
# Search and user agents should be allowed; training bots are listed for information.
ROBOTS_TOKENS = {
    "OAI-SearchBot": "search", "ChatGPT-User": "user", "Claude-SearchBot": "search",
    "Claude-User": "user", "PerplexityBot": "search", "Perplexity-User": "user",
    "GPTBot": "training", "ClaudeBot": "training", "Google-Extended": "training",
}
BLOCK_CODES = {401, 403, 406, 429, 451, 503}
CHALLENGE = re.compile(r"captcha|verify you are (a )?human|access denied|just a moment|"
                       r"attention required|unusual traffic|are you a robot|cf-chl|bot detection", re.I)

CURRENCY = r"(?:US\$|C\$|A\$|[$€£¥₹]|USD|EUR|GBP|CHF|CAD|AUD)"
NUM = r"\d(?:[\d.,]*\d)?"
PRICE_RE = re.compile(rf"{CURRENCY}\s?{NUM}|{NUM}\s?(?:€|£|USD|EUR|GBP|CHF|kr\b)")
PATTERNS = {
    "stock": re.compile(r"\bin stock\b|\bout of stock\b|\bsold out\b|\bonly \d+ left\b|"
                        r"\bships (?:today|tomorrow|in \d+)|\bavailable now\b|\bback ?order", re.I),
    "returns": re.compile(r"\b\d{1,3}[- ]day(?:s)? (?:free )?returns?\b|\breturn policy\b|\bfree returns\b|"
                          r"\breturns? (?:within|for) \d+ days\b|\b\d+[- ]day return|\bmoney[- ]back\b|\brefund", re.I),
    "warranty": re.compile(r"\b\d+[- ](?:year|yr|month)s? (?:limited )?warranty\b|\bwarranty\b|\bguarantee", re.I),
    "shipping": re.compile(r"\bfree (?:shipping|delivery)\b|\bshipping\b|\bdelivery\b", re.I),
    "trust": re.compile(r"\bauthori[sz]ed (?:dealer|retailer|reseller|seller)\b|\bofficial (?:store|retailer|site|shop)\b|"
                        r"\bsold by\b|\bships from\b", re.I),
    "reviews": re.compile(r"\b\d[\d,.]*\s*(?:k\s*)?(?:reviews?|ratings?)\b", re.I),
    "rating": re.compile(r"\b[0-5](?:[.,]\d)?\s*(?:out of 5|/\s?5|stars?)\b", re.I),
    "guest": re.compile(r"\bguest checkout\b|\bcheck ?out as (?:a )?guest\b|\bcontinue as (?:a )?guest\b", re.I),
    "login": re.compile(r"\bsign in\b|\blog ?in\b|\bcreate (?:an )?account\b|\bregister\b", re.I),
    "discount": re.compile(r"(\d{1,2})\s?%\s?off\b|\bsave\s?(\d{1,2})\s?%|(?<![\w.])-(\d{1,2})\s?%", re.I),
}


def fetch(url, ua, limit=4_000_000, timeout=20):
    headers = {"User-Agent": ua, "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
               "Accept-Language": "en-US,en;q=0.9", "Accept-Encoding": "gzip, deflate"}
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw, status, final, hdrs = r.read(limit), r.status, r.geturl(), r.headers
    except urllib.error.HTTPError as e:
        try:
            raw = e.read(limit)
        except Exception:
            raw = b""
        status, final, hdrs = e.code, url, e.headers
    except Exception as e:  # DNS, TLS, timeout, proxy refusal
        return {"status": None, "error": f"{type(e).__name__}: {e}", "final_url": url, "body": "", "ctype": ""}
    enc = (hdrs.get("Content-Encoding") or "").lower() if hdrs else ""
    try:
        if "gzip" in enc:
            raw = gzip.decompress(raw)
        elif "deflate" in enc:
            raw = zlib.decompress(raw)
    except Exception:
        pass
    ctype = (hdrs.get("Content-Type") or "") if hdrs else ""
    m = re.search(r"charset=([\w-]+)", ctype)
    try:
        body = raw.decode(m.group(1) if m else "utf-8", errors="replace")
    except LookupError:
        body = raw.decode("utf-8", errors="replace")
    return {"status": status, "error": None, "final_url": final, "body": body, "ctype": ctype}


class PageParser(HTMLParser):
    SKIP = {"script", "style", "noscript", "template", "svg"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text, self.jsonld, self.meta, self.itemprops = [], [], {}, {}
        self.title, self._skip, self._in_title, self._in_ld = "", 0, False, False
        self._ld_buf = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "script" and (a.get("type") or "").lower().strip() == "application/ld+json":
            self._in_ld, self._ld_buf = True, []
        if tag == "title":
            self._in_title = True
        if tag == "meta":
            key = a.get("property") or a.get("name") or a.get("itemprop")
            if key and a.get("content"):
                self.meta[key.lower()] = a["content"]
        if a.get("itemprop") and a.get("content"):
            self.itemprops.setdefault(a["itemprop"], a["content"])
        if tag in self.SKIP:
            self._skip += 1
        if tag in ("br", "p", "div", "li", "tr", "h1", "h2", "h3", "h4", "section"):
            self.text.append("\n")

    def handle_endtag(self, tag):
        if tag == "script" and self._in_ld:
            self._in_ld = False
            self.jsonld.append("".join(self._ld_buf))
        if tag == "title":
            self._in_title = False
        if tag in self.SKIP and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if self._in_ld:
            self._ld_buf.append(data)
        elif self._in_title:
            self.title += data
        elif not self._skip:
            self.text.append(data)


def walk(node, out):
    if isinstance(node, list):
        for n in node:
            walk(n, out)
    elif isinstance(node, dict):
        types = node.get("@type")
        types = types if isinstance(types, list) else [types]
        for t in types:
            if isinstance(t, str):
                out.setdefault(t, []).append(node)
        for v in node.values():
            if isinstance(v, (dict, list)):
                walk(v, out)


def jsonld_facts(blocks):
    found, errors = {}, 0
    for b in blocks:
        try:
            walk(json.loads(b.strip()), found)
        except Exception:
            errors += 1
    facts = {"types": sorted(found), "parse_errors": errors}
    offers = found.get("Offer", []) + found.get("AggregateOffer", [])
    if offers:
        o = offers[0]
        facts["price"] = o.get("price") or o.get("lowPrice")
        facts["currency"] = o.get("priceCurrency")
        facts["availability"] = str(o.get("availability", "")).rsplit("/", 1)[-1] or None
        facts["return_policy_in_offer"] = bool(o.get("hasMerchantReturnPolicy"))
        facts["shipping_details"] = bool(o.get("shippingDetails"))
        seller = o.get("seller")
        if isinstance(seller, dict):
            facts["seller"] = seller.get("name")
    rating = found.get("AggregateRating", [])
    if rating:
        facts["rating"] = rating[0].get("ratingValue")
        facts["review_count"] = rating[0].get("reviewCount") or rating[0].get("ratingCount")
    if found.get("MerchantReturnPolicy"):
        p = found["MerchantReturnPolicy"][0]
        facts["return_days"] = p.get("merchantReturnDays")
        facts["return_policy_in_offer"] = True
    if found.get("OfferShippingDetails"):
        facts["shipping_details"] = True
    return facts


def snippet(text, m, width=45):
    s, e = max(0, m.start() - width), min(len(text), m.end() + width)
    out = re.sub(r"\s+", " ", text[s:e]).strip()
    if s > 0 and " " in out:
        out = out.split(" ", 1)[1]
    if e < len(text) and " " in out:
        out = out.rsplit(" ", 1)[0]
    return out


def text_facts(text):
    flat = re.sub(r"[ \t\r\f\v]+", " ", text)
    words = len(re.findall(r"\w+", flat))
    facts = {"visible_words": words}
    m = PRICE_RE.search(flat)
    if m:
        facts["first_price"] = m.group(0).strip()
        facts["first_price_position_pct"] = round(100 * m.start() / max(1, len(flat)))
        facts["first_price_context"] = snippet(flat, m)
    for key, rx in PATTERNS.items():
        if key == "discount":
            pcts = [int(next(g for g in mm.groups() if g)) for mm in rx.finditer(flat)]
            facts["discounts_pct"] = sorted(set(pcts))
            continue
        mm = rx.search(flat)
        facts[key] = snippet(flat, mm) if mm else None
    return facts


def locate_price(text, price):
    """Find the structured-data price in the visible text and return its position."""
    try:
        val = float(str(price).replace(",", ""))
    except (TypeError, ValueError):
        return None
    forms = {f"{val:,.2f}", f"{val:.2f}", f"{val:,.0f}" if val == int(val) else f"{val:.2f}"}
    flat = re.sub(r"\s+", " ", text)
    for form in sorted(forms, key=len, reverse=True):
        m = re.search(rf"(?<![\d.,]){re.escape(form)}(?![\d])", flat)
        if m:
            return {"found": form, "position_pct": round(100 * m.start() / max(1, len(flat))), "context": snippet(flat, m)}
    return None


def analyse(body):
    p = PageParser()
    try:
        p.feed(body)
    except Exception:
        pass
    text = "".join(p.text)
    tf, ld = text_facts(text), jsonld_facts(p.jsonld)
    if ld.get("price") is not None:
        tf["structured_price_in_text"] = locate_price(text, ld["price"])
    return p, tf, ld


def access_row(name, res, base_len):
    st, body = res["status"], res["body"]
    if res["error"]:
        return {"client": name, "status": None, "verdict": "error", "note": res["error"][:120]}
    blocked = st in BLOCK_CODES or bool(CHALLENGE.search(body[:20000]) and len(body) < 60000)
    note = ""
    if not blocked and base_len and len(body) < 0.2 * base_len:
        note = f"got {len(body):,} bytes against {base_len:,} for the browser: probably a reduced page"
    return {"client": name, "status": st, "verdict": "blocked" if blocked else "ok", "note": note}


def robots_check(url):
    parts = urllib.parse.urlsplit(url)
    robots_url = f"{parts.scheme}://{parts.netloc}/robots.txt"
    res = fetch(robots_url, BROWSER_UA, limit=500_000)
    out = {"url": robots_url, "status": res["status"], "rules": {}}
    if res["status"] is None:
        out["note"] = res["error"]
        return out
    if res["status"] in (401, 403, 429) or res["status"] >= 500:
        out["note"] = f"robots.txt answered {res['status']}: rules could not be read"
        return out
    if res["status"] >= 400:
        out["note"] = "no robots.txt: everything is allowed"
        for t, kind in ROBOTS_TOKENS.items():
            out["rules"][t] = {"kind": kind, "allowed": True}
        return out
    rp = urllib.robotparser.RobotFileParser()
    rp.parse(res["body"].splitlines())
    for t, kind in ROBOTS_TOKENS.items():
        out["rules"][t] = {"kind": kind, "allowed": rp.can_fetch(t, url)}
    return out


def ucp_check(url):
    parts = urllib.parse.urlsplit(url)
    u = f"{parts.scheme}://{parts.netloc}/.well-known/ucp"
    res = fetch(u, BROWSER_UA, limit=200_000)
    ok = res["status"] == 200 and res["body"].lstrip()[:1] in ("{", "[")
    return {"url": u, "status": res["status"], "present": ok}


def checkout_check(url):
    res = fetch(url, BROWSER_UA)
    if res["error"]:
        return {"url": url, "error": res["error"]}
    _, tf, _ = analyse(res["body"])
    final = res["final_url"]
    to_login = bool(re.search(r"login|signin|sign-in|sign_in|account|register|auth", urllib.parse.urlsplit(final).path, re.I))
    return {"url": url, "status": res["status"], "final_url": final, "redirected_to_login": to_login,
            "guest_option": tf.get("guest"), "login_prompt": tf.get("login")}


CHECK_NAMES = ["1 Price readable", "2 All-in total", "3 Reviews readable", "4 Stock stated", "5 Returns and warranty",
               "6 Seller trust", "7 Discount sanity", "8 Narrow job", "9 Guest checkout", "10 Agent access",
               "11 Machine-readable offer", "12 Software: API and MCP"]


def score(page, tf, ld, access, robots, ucp, checkout):
    s = {}
    first = access[0]
    if first["verdict"] in ("blocked", "error"):
        note = (f"the site refused even the browser request ({first['status'] or first['note']}): "
                "a bot wall on scripted requests or a network restriction. Check the page by hand or in a browser.")
        return {k: ("unknown", note) for k in CHECK_NAMES}
    words = tf["visible_words"]
    js_only = words < 150
    price_seen = tf.get("first_price") or ld.get("price") or page.itemprops.get("price")
    sp = tf.get("structured_price_in_text")
    if sp:
        s["1 Price readable"] = ("pass", f"JSON-LD price {ld.get('price')} {ld.get('currency') or ''} also in the text at {sp['position_pct']}%: \"{sp['context']}\"")
    elif price_seen:
        s["1 Price readable"] = ("pass", f"first price in the text: {tf.get('first_price')} at {tf.get('first_price_position_pct', '?')}%; JSON-LD: {ld.get('price')} {ld.get('currency') or ''}. Check it is the product's price")
    else:
        s["1 Price readable"] = ("fix", "no price in the raw HTML or JSON-LD" + (" (page looks rendered by JavaScript)" if js_only else ""))
    ship = tf.get("shipping")
    later = ship and re.search(r"(?:calculated|shown|added|confirmed) at checkout", ship, re.I)
    s["2 All-in total"] = ("fix" if later else "pass" if ship else "unknown", ship or "no shipping or fee terms found in the text")
    rev = ld.get("review_count") or tf.get("reviews")
    s["3 Reviews readable"] = ("pass" if rev else "fix", f"JSON-LD rating {ld.get('rating')} from {ld.get('review_count')}; text: {tf.get('reviews')}" if rev else "no rating or review count in the HTML")
    stock = ld.get("availability") or tf.get("stock")
    s["4 Stock stated"] = ("pass" if stock else "fix", str(stock) if stock else "no availability in the HTML")
    ret = ld.get("return_days") or ld.get("return_policy_in_offer") or tf.get("returns")
    war = tf.get("warranty")
    s["5 Returns and warranty"] = ("pass" if ret and war else ("fix" if not ret else "unknown"),
                                   f"returns: {ld.get('return_days') or tf.get('returns')}; warranty: {war}")
    s["6 Seller trust"] = ("pass" if tf.get("trust") or ld.get("seller") else "unknown",
                           tf.get("trust") or (f"JSON-LD seller: {ld['seller']}" if ld.get("seller") else "no seller or dealer statement found"))
    d = tf.get("discounts_pct") or []
    if any(x > 50 for x in d):
        s["7 Discount sanity"] = ("fix", f"discounts found: {d}%. Above 50% off, agents avoided the deal. If the number compares against other brands' retail prices, judge it by hand")
    else:
        s["7 Discount sanity"] = ("pass", f"discounts found: {d}%" if d else "no percentage discounts found")
    s["8 Narrow job"] = ("judge", "read the title and first screen: does it name one use case and buyer?")
    if checkout:
        if checkout.get("error"):
            s["9 Guest checkout"] = ("unknown", checkout["error"])
        elif checkout["redirected_to_login"] and not checkout.get("guest_option"):
            s["9 Guest checkout"] = ("fix", f"checkout went to {checkout['final_url']} with no guest option in the text")
        elif checkout.get("guest_option"):
            s["9 Guest checkout"] = ("pass", checkout["guest_option"])
        else:
            s["9 Guest checkout"] = ("unknown", "no guest or login wording found: try a checkout by hand")
    else:
        s["9 Guest checkout"] = ("unknown", "pass --checkout with a cart or checkout URL, or try it by hand")
    blocked = [r["client"] for r in access if r["verdict"] == "blocked"]
    offline = first["verdict"] == "not run"
    disallowed = [t for t, r in robots.get("rules", {}).items() if r["kind"] != "training" and not r["allowed"]]
    if offline:
        s["10 Agent access"] = ("unknown", "offline mode: run against the live URL")
    elif blocked or disallowed:
        s["10 Agent access"] = ("fix", f"blocked: {blocked or 'none'}; robots.txt disallows: {disallowed or 'none'}")
    elif any(r["verdict"] == "error" for r in access):
        s["10 Agent access"] = ("unknown", "some requests failed; see the access table")
    else:
        s["10 Agent access"] = ("pass", "every agent user agent got the page and robots.txt allows search and user agents")
    has_offer = "Product" in ld.get("types", []) and ld.get("price")
    key = [t for t in ("Product", "ProductGroup", "Offer", "AggregateOffer", "AggregateRating", "MerchantReturnPolicy", "OfferShippingDetails") if t in ld.get("types", [])]
    ucp_txt = "not run" if ucp.get("status") == "not run" else ("present" if ucp.get("present") else "absent")
    s["11 Machine-readable offer"] = ("pass" if has_offer else "fix",
                                      f"JSON-LD: {', '.join(key) or 'no Product or Offer'}; /.well-known/ucp: {ucp_txt}")
    s["12 Software: API and MCP"] = ("judge", "software only: look for a public API, an official MCP server and terms on automated use")
    return s


def run(url, checkout_url=None, html_file=None):
    if html_file:
        with open(html_file, encoding="utf-8", errors="replace") as f:
            body = f.read()
        base = {"status": "file", "error": None, "final_url": url, "body": body}
        access = [{"client": "Saved HTML", "status": "file", "verdict": "not run",
                   "note": "offline mode: access, robots.txt and UCP checks need the live site"}]
        robots = {"url": None, "status": "not run", "rules": {}, "note": "offline mode"}
        ucp = {"url": None, "status": "not run", "present": False}
    else:
        base = fetch(url, BROWSER_UA)
        ok = base["status"] is not None and base["status"] < 400
        access = [{"client": "Browser", "status": base["status"],
                   "verdict": "ok" if ok else ("error" if base["error"] else "blocked"), "note": base["error"] or ""}]
        for name, ua in AGENT_UAS.items():
            access.append(access_row(name, fetch(url, ua), len(base["body"])))
        robots = robots_check(url)
        ucp = ucp_check(url)
    page, tf, ld = analyse(base["body"])
    checkout = checkout_check(checkout_url) if checkout_url else None
    return {
        "url": url, "fetched_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "final_url": base["final_url"], "title": page.title.strip(), "access": access, "robots": robots,
        "text": tf, "jsonld": ld, "meta_price": page.meta.get("product:price:amount") or page.meta.get("og:price:amount"),
        "ucp": ucp, "checkout": checkout, "checks": score(page, tf, ld, access, robots, ucp, checkout),
    }


def to_markdown(r):
    L = [f"# Agent view: {r['url']}", "", f"Fetched {r['fetched_utc']}. Raw HTML, no JavaScript.", ""]
    if r["title"]:
        L += [f"Title: {r['title']}", ""]
    L += ["## Access", "", "| Client | Status | Verdict | Note |", "|---|---|---|---|"]
    for a in r["access"]:
        L.append(f"| {a['client']} | {a['status']} | {a['verdict']} | {a['note']} |")
    rb = r["robots"]
    L += ["", f"## robots.txt ({rb['status']})", ""]
    if rb.get("note"):
        L += [rb["note"], ""]
    if rb.get("rules"):
        L += ["| Crawler | Kind | Allowed |", "|---|---|---|"]
        for t, v in rb["rules"].items():
            L.append(f"| {t} | {v['kind']} | {'yes' if v['allowed'] else 'no'} |")
    t, ld = r["text"], r["jsonld"]
    L += ["", "## What the raw HTML shows", "",
          f"- Visible words: {t['visible_words']:,}" + (" (very few: the page probably renders with JavaScript)" if t["visible_words"] < 150 else ""),
          f"- First price in the text: {t.get('first_price') or 'none'}" + (f" at {t['first_price_position_pct']}% of the text: \"{t['first_price_context']}\"" if t.get("first_price") else ""),
          f"- JSON-LD: {', '.join(ld.get('types', [])) or 'none'}; price {ld.get('price')} {ld.get('currency') or ''}; availability {ld.get('availability')}; rating {ld.get('rating')} from {ld.get('review_count')} reviews",
          f"- Meta price: {r['meta_price']}"]
    for key in ("stock", "reviews", "rating", "returns", "warranty", "shipping", "trust"):
        val = '"' + t[key] + '"' if t.get(key) else "not found"
        L.append(f"- {key.capitalize()}: {val}")
    L.append(f"- Percentage discounts: {t.get('discounts_pct') or 'none'}")
    L.append(f"- /.well-known/ucp: {'present' if r['ucp']['present'] else 'absent'} ({r['ucp']['status']})")
    if r["checkout"]:
        c = r["checkout"]
        L += ["", "## Checkout", ""]
        if c.get("error"):
            L.append(f"- Error: {c['error']}")
        else:
            L += [f"- {c['url']} returned {c['status']} and ended at {c['final_url']}",
                  f"- Redirected to a login page: {'yes' if c['redirected_to_login'] else 'no'}",
                  f"- Guest option: {c.get('guest_option') or 'not found'}",
                  f"- Login prompt: {c.get('login_prompt') or 'not found'}"]
    L += ["", "## Checks (script view: confirm each one on the page)", "", "| Check | Result | Evidence |", "|---|---|---|"]
    for k, (res, ev) in r["checks"].items():
        L.append(f"| {k} | {res} | {str(ev).replace('|', '/')} |")
    L += ["", "A 200 for an AI user agent means the server does not block that name. Real agents also run full browsers from known IP ranges, so confirm with the buyer test."]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description="See a page the way an AI shopping agent reads it.")
    ap.add_argument("url")
    ap.add_argument("--checkout", help="cart or checkout URL, to check for a login wall")
    ap.add_argument("--json", action="store_true", help="print JSON instead of markdown")
    ap.add_argument("--html", help="analyse a saved copy of the page source instead of fetching it")
    ap.add_argument("--robots", help="with --html: a saved copy of the site's robots.txt")
    args = ap.parse_args()
    url = args.url if re.match(r"https?://", args.url) else "https://" + args.url
    r = run(url, args.checkout, args.html)
    if args.html and args.robots:
        rp = urllib.robotparser.RobotFileParser()
        with open(args.robots, encoding="utf-8", errors="replace") as f:
            rp.parse(f.read().splitlines())
        r["robots"] = {"url": args.robots, "status": "file", "note": "from the saved file",
                       "rules": {t: {"kind": k, "allowed": rp.can_fetch(t, url)} for t, k in ROBOTS_TOKENS.items()}}
    print(json.dumps(r, indent=2, default=str) if args.json else to_markdown(r))
    return 0 if r["access"][0]["verdict"] in ("ok", "not run") else 2


if __name__ == "__main__":
    sys.exit(main())
