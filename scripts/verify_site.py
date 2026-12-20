from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"


class A11yAuditParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.html_lang = None
        self.ids: set[str] = set()
        self.aria_controls: list[str] = []
        self.missing_alt_imgs: list[str] = []
        self.has_main_content = False
        self.headings: list[int] = []
        self._in_btn = False
        self._btn_has_label = False
        self._btn_text: list[str] = []
        self.empty_buttons: int = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]):
        attr_map = {k.lower(): (v if v is not None else "") for k, v in attrs}
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self.headings.append(int(tag[1]))
        if tag == "html":
            self.html_lang = attr_map.get("lang", "").strip()
        if "id" in attr_map and attr_map["id"]:
            self.ids.add(attr_map["id"])
        if tag == "main" and attr_map.get("id") == "main-content":
            self.has_main_content = True
        if "aria-controls" in attr_map and attr_map["aria-controls"]:
            self.aria_controls.extend(attr_map["aria-controls"].split())
        if tag == "img":
            alt = attr_map.get("alt")
            if alt is None:
                self.missing_alt_imgs.append(attr_map.get("src", "<unknown>"))
            elif not alt.strip() and attr_map.get("aria-hidden") != "true" and attr_map.get("role") != "presentation":
                self.missing_alt_imgs.append(attr_map.get("src", "<empty-alt>"))
        if tag == "button":
            self._in_btn = True
            self._btn_text = []
            self._btn_has_label = bool(
                attr_map.get("aria-label", "").strip() or attr_map.get("aria-labelledby", "").strip()
            )

    def handle_data(self, data: str):
        if self._in_btn and data.strip():
            self._btn_text.append(data.strip())

    def handle_endtag(self, tag: str):
        if tag == "button" and self._in_btn:
            if not self._btn_has_label and not "".join(self._btn_text).strip():
                self.empty_buttons += 1
            self._in_btn = False


def resolve_html_file(url_path: str) -> Path | None:
    p = url_path.split("#", 1)[0].split("?", 1)[0]
    if not p.startswith("/"):
        return None
    if p == "/":
        cand = DIST / "index.html"
        return cand if cand.exists() else None
    cand = DIST / p.lstrip("/")
    if cand.is_file():
        return cand
    if cand.is_dir() and (cand / "index.html").exists():
        return cand / "index.html"
    alt = DIST / (p.strip("/") + "/index.html")
    if alt.exists():
        return alt
    return None


def resolve_dist_target(url_path: str) -> tuple[bool, str]:
    if not url_path.startswith("/"):
        return True, ""
    if "#" in url_path:
        base, frag = url_path.split("#", 1)
    else:
        base, frag = url_path, ""

    target_file = resolve_html_file(base or "/")
    if target_file is None:
        return False, "missing target path"
    if frag and target_file.suffix.lower() in {".html", ".htm"}:
        txt = target_file.read_text(encoding="utf-8", errors="ignore")
        if f'id="{frag}"' not in txt and f"id='{frag}'" not in txt:
            return False, f"missing fragment id #{frag} in {target_file.relative_to(DIST).as_posix()}"
    return True, ""


def main() -> int:
    errors: list[str] = []

    required_files = [
        "index.html",
        "404.html",
        "sw.js",
        "site.webmanifest",
        "sitemap.xml",
        "feed.xml",
        "search-index.json",
        "robots.txt",
        "llms.txt",
        ".well-known/security.txt",
        "i18n/sw-full.json",
        "news/index.html",
        "datasets/index.html",
        "tools/index.html",
        "people/index.html",
        "publications/index.html",
        "collaborations/index.html",
        "resources/index.html",
        "annual-report/index.html",
        "fact-sheet/index.html",
        "images/media-kit/saail-share-card-en.png",
        "images/media-kit/saail-share-card-sw.png",
        "models/cloves_mobilenetv3s.onnx",
        "models/cloves_mobilenetv3s_meta.json",
        "models/cassava_mobilenetv3s.onnx",
        "models/cassava_mobilenetv3s_meta.json",
        "vendor/ort/ort.wasm.min.js",
        "vendor/ort/ort-wasm-simd-threaded.mjs",
        "vendor/ort/ort-wasm-simd-threaded.wasm",
        "images/demo/clove_grade1.jpg",
        "images/demo/clove_grade2.jpg",
        "images/demo/clove_grade3.jpg",
        "images/demo/clove_grade4.jpg",
        "images/demo/cassava_0_cbb.jpg",
        "images/demo/cassava_1_cbsd.jpg",
        "images/demo/cassava_2_cgm.jpg",
        "images/demo/cassava_3_cmd.jpg",
        "images/demo/cassava_4_healthy.jpg",
    ]
    for rel in required_files:
        if not (DIST / rel).exists():
            errors.append(f"Missing required build output: dist/{rel}")

    sw_path = DIST / "sw.js"
    if sw_path.exists():
        sw_txt = sw_path.read_text(encoding="utf-8", errors="ignore")
        sw_cache_m = re.search(r"CACHE_NAME\s*=\s*'([^']+)'", sw_txt)
        tools_astro = ROOT / "src" / "pages" / "tools.astro"
        if sw_cache_m and tools_astro.exists():
            t_txt = tools_astro.read_text(encoding="utf-8", errors="ignore")
            t_cache_m = re.search(r"caches\.open\('([^']+)'\)", t_txt)
            if t_cache_m and t_cache_m.group(1) != sw_cache_m.group(1):
                errors.append(
                    f"PWA cache name mismatch: sw.js has '{sw_cache_m.group(1)}' vs tools.astro '{t_cache_m.group(1)}'"
                )
        core_block = re.search(r"CORE_SHELL\s*=\s*\[(.*?)\]", sw_txt, re.S)
        if core_block:
            for route in re.findall(r"'(/[^']*)'", core_block.group(1)):
                if resolve_html_file(route) is None:
                    errors.append(f"sw.js CORE_SHELL route missing in dist/: {route}")

    models_dir = DIST / "models"
    if models_dir.exists():
        for extra in models_dir.glob("*.data"):
            errors.append(f"Unexpected external ONNX weight sidecar found: dist/models/{extra.name}")

    gallery_thumbs = DIST / "images" / "gallery" / "thumbs"
    if not gallery_thumbs.exists() or len(list(gallery_thumbs.glob("*.webp"))) < 9:
        errors.append("Expected at least 9 optimized WebP gallery thumbnails in dist/images/gallery/thumbs/")

    news_html = DIST / "news" / "index.html"
    if news_html.exists():
        news_raw = news_html.read_text(encoding="utf-8", errors="ignore")
        if 'name="robots" content="noindex' in news_raw:
            errors.append("dist/news/index.html must be indexable (found noindex)")

    # Validate sitemap.xml
    sm_path = DIST / "sitemap.xml"
    if sm_path.exists():
        try:
            sm_root = ET.parse(sm_path).getroot()
            ns = {
                "sm": "http://www.sitemaps.org/schemas/sitemap/0.9",
                "im": "http://www.google.com/schemas/sitemap-image/1.1",
            }
            locs = [el.text or "" for el in sm_root.findall("sm:url/sm:loc", ns)]
            img_locs = [el.text or "" for el in sm_root.findall("sm:url/im:image/im:loc", ns)]
            if len(locs) < 37:
                errors.append(f"sitemap.xml has only {len(locs)} URLs (expected >= 37)")
            if "https://saaillab.github.io/news/" not in locs:
                errors.append("sitemap.xml missing https://saaillab.github.io/news/")
            if "https://saaillab.github.io/fact-sheet/" not in locs:
                errors.append("sitemap.xml missing https://saaillab.github.io/fact-sheet/")
            for loc in locs:
                if loc.startswith("https://saaillab.github.io/"):
                    rel_path = "/" + loc[len("https://saaillab.github.io/") :]
                    html_file = resolve_html_file(rel_path)
                    if html_file is None:
                        errors.append(f"sitemap.xml URL missing in dist/: {loc}")
                    elif html_file.suffix == ".html":
                        raw_can = html_file.read_text(encoding="utf-8", errors="ignore")
                        cm = re.search(r'<link\s+rel="canonical"\s+href="([^"]+)"', raw_can)
                        if not cm or cm.group(1) != loc:
                            errors.append(
                                f"Canonical mismatch in dist/{html_file.relative_to(DIST).as_posix()}: got '{cm.group(1) if cm else 'MISSING'}', expected '{loc}'"
                            )
            for iloc in img_locs:
                if iloc.startswith("https://saaillab.github.io/"):
                    rel_path = "/" + iloc[len("https://saaillab.github.io/") :]
                    if resolve_html_file(rel_path) is None:
                        errors.append(f"sitemap.xml image asset missing in dist/: {iloc}")
            for blocked in ["cultureseeds", "/cropguard/", "phd-dissertation-2023", "intelligent-greenhouse-arduino-2016"]:
                if any(blocked in u for u in locs):
                    errors.append(f"sitemap.xml contains blocked route: {blocked}")
        except Exception as exc:
            errors.append(f"Invalid sitemap.xml: {exc}")

    # Validate feed.xml
    feed_path = DIST / "feed.xml"
    if feed_path.exists():
        try:
            feed_root = ET.parse(feed_path).getroot()
            items = feed_root.findall("./channel/item")
            if len(items) != 15:
                errors.append(f"feed.xml expected 15 SAAIL Lab items, found {len(items)}")
        except Exception as exc:
            errors.append(f"Invalid feed.xml: {exc}")

    # Validate search-index.json
    idx_path = DIST / "search-index.json"
    if idx_path.exists():
        try:
            entries = json.loads(idx_path.read_text(encoding="utf-8"))
            if not isinstance(entries, list) or len(entries) < 25:
                errors.append("search-index.json missing expected entries")
            urls = {e.get("url") for e in entries if isinstance(e, dict)}
            for expected_url in ["/news/", "/tools/#live-demo", "/tools/#bias-card", "/collaborations/#network-map", "/resources/#speaking", "/annual-report/", "/datasets/#explorer", "/fact-sheet/", "/hiring/#track-matcher"]:
                if expected_url not in urls:
                    errors.append(f"search-index.json missing {expected_url}")
            for u in urls:
                if isinstance(u, str) and u.startswith("/"):
                    ok, why = resolve_dist_target(u)
                    if not ok:
                        errors.append(f"search-index.json broken URL {u}: {why}")
            for e in entries:
                if isinstance(e, dict) and e.get("category") in {"Paper", "Project"}:
                    kw = str(e.get("keywords", "")).lower()
                    if "akili mnemba" not in kw:
                        errors.append(f"search-index.json missing Kiswahili keywords for '{e.get('title', '')[:45]}'")
        except Exception as exc:
            errors.append(f"Invalid search-index.json: {exc}")

    # Check SW_TRANSLATIONS + sw-full.json terminology ('bandia' strictly forbidden; use 'Akili Mnemba')
    for src_root in (ROOT / "src", ROOT / "public" / "i18n"):
        if src_root.exists():
            for f in sorted(src_root.rglob("*")):
                if f.is_file() and f.suffix.lower() in {".ts", ".js", ".astro", ".json"}:
                    ftxt = f.read_text(encoding="utf-8", errors="ignore")
                    if re.search(r"bandia", ftxt, re.I):
                        errors.append(f"Forbidden Kiswahili term 'bandia' (use 'Akili Mnemba') in {f.relative_to(ROOT).as_posix()}")

    sw_json_path = DIST / "i18n" / "sw-full.json"
    if sw_json_path.exists():
        try:
            sw_json_txt = sw_json_path.read_text(encoding="utf-8")
            metrics_path = ROOT / "src" / "data" / "scholar-metrics.json"
            if metrics_path.exists():
                m_data = json.loads(metrics_path.read_text(encoding="utf-8"))
                cites_int = int(m_data.get("citations", 0))
                cites_comma = f"{cites_int:,}"
                if f"{cites_comma} Google Scholar citations" not in sw_json_txt or f"nukuu {cites_comma} za Google Scholar" not in sw_json_txt:
                    errors.append(f"Citation parity mismatch in dist/i18n/sw-full.json (expected {cites_comma})")
                llms_dist = DIST / "llms.txt"
                if llms_dist.exists() and f"{cites_comma} citations" not in llms_dist.read_text(encoding="utf-8", errors="ignore"):
                    errors.append(f"Citation parity mismatch in dist/llms.txt (expected {cites_comma} citations)")
                idx_dist = DIST / "index.html"
                if idx_dist.exists():
                    idx_raw = idx_dist.read_text(encoding="utf-8", errors="ignore")
                    if cites_comma not in idx_raw or f"{cites_int} citations" not in idx_raw:
                        errors.append(f"Citation parity mismatch in dist/index.html (expected {cites_comma} / {cites_int} citations)")
            sw_data = json.loads(sw_json_txt)
            sw_blocks = sw_data.get("blocks", {})
            sw_titles = sw_data.get("titles", {})
            sw_placeholders = sw_data.get("placeholders", {})
            sw_ui = sw_data.get("ui", {})
            if not isinstance(sw_blocks, dict) or len(sw_blocks) < 1000:
                errors.append(f"dist/i18n/sw-full.json has unexpected small blocks count: {len(sw_blocks)}")
            for sec_name, sec_dict in (("blocks", sw_blocks), ("titles", sw_titles), ("placeholders", sw_placeholders), ("ui", sw_ui)):
                for k, v in sec_dict.items():
                    if not isinstance(v, str) or not v.strip():
                        errors.append(f"Empty Kiswahili translation in sw-full.json [{sec_name}]: {k[:60]}")
                    elif re.search(r"bandia", v, re.I):
                        errors.append(f"Forbidden 'bandia' in sw-full.json [{sec_name}]: {k[:60]}")
                    k_ph = sorted(re.findall(r"\[\[\d+\]\]", k))
                    v_ph = sorted(re.findall(r"\[\[\d+\]\]", v))
                    if k_ph != v_ph:
                        errors.append(f"Placeholder mismatch in sw-full.json [{sec_name}] '{k[:50]}': {k_ph} != {v_ph}")
        except Exception as exc:
            errors.append(f"Invalid dist/i18n/sw-full.json: {exc}")

    # Validate all HTML outputs (including 404.html)
    restricted_patterns = [
        (r"Dr\.\s+Innocent|Dr\.\s+Nyalala|honorificPrefix", "Dr. or honorificPrefix"),
        (r"\bWSDSAI\b", "WSDSAI acronym"),
        (r"Saleh Haji Othman", "Saleh Haji Othman"),
        (r"Saleh Salim Abdulla", "Saleh Salim Abdulla"),
        (r"@egerton\.ac\.ke", "@egerton.ac.ke email"),
        (r"\u2014", "em-dash character"),
        (r"iitmz\.ac\.in/labs", "invalid iitmz.ac.in/labs URL"),
        (r"akili\s+bandia", "deprecated 'akili bandia' term (use 'Akili Mnemba')"),
    ]
    no_under_review_patterns = [
        (r"Manuscript\s+Under\s+(?:Peer\s+)?Review", "under-review manuscript phrase"),
        (r"Under\s+Peer\s+Review", "under-review status"),
        (r"Under\s+Review\s*·", "under-review venue tag"),
        (r"\bcropguardnet\b", "under-review CropGuardNet slug/name"),
        (r"capture-session-confounding-cloves", "under-review capture-session slug"),
        (r"digital-authoritarianism-east-africa", "under-review digital-authoritarianism slug"),
        (r"digital-ag-platform-failure-east-africa", "under-review digital-ag-platform slug"),
        (r"institutional-drivers-digital-ag-ssa", "under-review institutional-drivers slug"),
        (r"images/papers/cropguardnet", "deleted CropGuardNet image path"),
        (r"images/papers/govtech", "deleted GovTech image path"),
        (r"fig6_confound|fig1_workflow", "deleted under-review clove image"),
    ]

    for extra_out in [DIST / "sitemap.xml", DIST / "feed.xml", DIST / "search-index.json", DIST / "llms.txt"]:
        if extra_out.exists():
            eraw = extra_out.read_text(encoding="utf-8", errors="ignore")
            for pat, desc in no_under_review_patterns:
                if re.search(pat, eraw, re.I):
                    errors.append(f"Under-review leak ({desc}) in dist/{extra_out.name}")

    for html_file in sorted(DIST.rglob("*.html")):
        rel = html_file.relative_to(DIST).as_posix()
        raw = html_file.read_text(encoding="utf-8", errors="ignore")
        is_culture_redirect = rel == "projects/cultureseeds/index.html"
        is_meta_refresh_stub = 'http-equiv="refresh"' in raw

        for pat, desc in restricted_patterns:
            if re.search(pat, raw):
                errors.append(f"Restricted pattern ({desc}) in dist/{rel}")

        for pat, desc in no_under_review_patterns:
            if re.search(pat, raw, re.I):
                errors.append(f"Under-review leak ({desc}) in dist/{rel}")

        if not is_culture_redirect and re.search(r"CultureSEEDS|US\$100K|100,000|FedSeaweed|unrestricted|Google\.org", raw, re.I):
            errors.append(f"Restricted unannounced grant term in dist/{rel}")

        if rel.startswith("papers/") and rel != "papers/index.html":
            if "Copy APA" in raw or "apa-box" in raw:
                errors.append(f"Forbidden APA citation box in dist/{rel}")

        for meta_tag in re.findall(r"<meta\b[^>]*>", raw):
            cm = re.search(r'content="([^"]*)"', meta_tag)
            if cm and ("<" in cm.group(1) or ">" in cm.group(1)):
                errors.append(f"Unescaped < or > in <meta> in dist/{rel}")

        for m in re.finditer(r'(?:href|src)="(/[^"]*)"', raw):
            target = m.group(1)
            if target.startswith("//"):
                continue
            ok, why = resolve_dist_target(target)
            if not ok:
                errors.append(f"Broken internal reference '{target}' ({why}) in dist/{rel}")

        for jm in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', raw, re.S):
            try:
                json.loads(jm.group(1))
            except Exception as exc:
                errors.append(f"Invalid JSON-LD in dist/{rel}: {exc}")

        # Security static checks
        if "Content-Security-Policy" not in raw:
            errors.append(f"Security missing Content-Security-Policy meta tag in dist/{rel}")
        if 'name="referrer"' not in raw:
            errors.append(f"Security missing referrer meta tag in dist/{rel}")
        for hm in re.finditer(r'(?:href|src)="(http://[^"]+)"', raw):
            http_url = hm.group(1)
            if http_url.startswith("http://www.w3.org/") or http_url.startswith("http://schema.org"):
                continue
            errors.append(f"Security plain http:// reference '{http_url}' in dist/{rel}")

        # WCAG static accessibility checks
        if not is_meta_refresh_stub:
            parser = A11yAuditParser()
            parser.feed(raw)
            if not parser.html_lang:
                errors.append(f"WCAG missing <html lang> in dist/{rel}")
            if not parser.has_main_content:
                errors.append(f"WCAG missing <main id='main-content'> in dist/{rel}")
            if parser.headings:
                if parser.headings[0] != 1:
                    errors.append(f"WCAG first heading is <h{parser.headings[0]}> (expected <h1>) in dist/{rel}")
                for h_idx in range(1, len(parser.headings)):
                    if parser.headings[h_idx] > parser.headings[h_idx - 1] + 1:
                        errors.append(
                            f"WCAG heading skip h{parser.headings[h_idx - 1]} -> h{parser.headings[h_idx]} in dist/{rel}"
                        )
            else:
                errors.append(f"WCAG no headings found in dist/{rel}")
            if parser.empty_buttons > 0:
                errors.append(f"WCAG {parser.empty_buttons} button(s) lack accessible label/text in dist/{rel}")
            if parser.missing_alt_imgs:
                errors.append(f"WCAG image(s) missing alt text ({parser.missing_alt_imgs[:2]}) in dist/{rel}")
            for ctrl_id in parser.aria_controls:
                if ctrl_id not in parser.ids:
                    errors.append(f"WCAG aria-controls target '#{ctrl_id}' missing in dist/{rel}")

    sec_txt = DIST / ".well-known" / "security.txt"
    if sec_txt.exists() and "Contact:" not in sec_txt.read_text(encoding="utf-8", errors="ignore"):
        errors.append("Security .well-known/security.txt missing Contact: entry")

    if errors:
        print(f"SITE VERIFICATION FAILED ({len(errors)} issue(s)):")
        for err in errors[:40]:
            print(" -", err)
        return 1

    print("SITE VERIFICATION PASSED (0 issues across dist/)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
