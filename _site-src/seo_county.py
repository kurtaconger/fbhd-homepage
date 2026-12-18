"""Shared bits for the 100 county guides (Dec 18 2026 search update): page-updated date, shorter titles and
descriptions that fit Bing's and Google's limits, and the ZIP code list.

nc_zips.json: every NC ZIP code with its town, grouped by the county GeoNames assigns it to
(GeoNames postal code data, CC BY 4.0, via the zipcodes-us npm package)."""
import json, os, html

PAGE_UPDATED = "2026-12-18"
PAGE_UPDATED_H = "December 18, 2026"
TITLE_MAX, DESC_MAX = 65, 160

ZIPS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "nc_zips.json"), encoding="utf-8"))
GEONAMES = '<a href="https://www.geonames.org/" target="_blank" rel="noopener">GeoNames</a> postal code data (CC BY 4.0): the ZIP codes and towns in the county.'


def title(full, n, what="ACA Plans"):
    for t in (f"{full}, NC Health Insurance 2027: All {n} {what}",
              f"{full} NC Health Insurance 2027: {n} {what}",
              f"{full} NC Health Insurance 2027"):
        if len(t) <= TITLE_MAX:
            return t
    return t


def desc(*parts):
    """First part always; add the next parts (in order, skipping any that do not fit) while the description stays within DESC_MAX."""
    out = parts[0]
    for p in parts[1:]:
        if len(out) + len(p) + 1 <= DESC_MAX:
            out += p
    out += "."
    assert 50 <= len(out) <= DESC_MAX, (len(out), out)
    return out


def key(name):
    k = {n.lower(): n for n in ZIPS}[name.lower()]
    return k


def towns(name):
    by = {}
    for z, t in ZIPS[key(name)]:
        by.setdefault(t, []).append(z)
    return sorted(by.items(), key=lambda kv: (-len(kv[1]), kv[0]))


def zips_section(name, full):
    rows = "".join(f"<li><strong>{html.escape(t)}:</strong> {', '.join(zs)}</li>" for t, zs in towns(name))
    n = len(ZIPS[key(name)])
    return f"""<section class="zip-list">
<h2 id="zip-codes">ZIP codes and towns in {full}</h2>
<p>The plans and prices on this page apply to everyone who lives in {full}, whatever their ZIP code. {"These are" if n > 1 else "This is"} the {n} ZIP code{"s" if n > 1 else ""} whose post office{"s are" if n > 1 else " is"} in {full}. A few North Carolina ZIP codes cross county lines; your plans depend on the county you live in, so if your ZIP code is shared with a neighboring county, check that county's guide too.</p>
<ul class="zip-towns">{rows}</ul>
</section>"""
