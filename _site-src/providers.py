r"""Provider directory pages: /providers/, /providers/<carrier>/ and one page per specialty, /providers/<carrier>/<specialty>/.

Data: ambetter_nc.json.gz, built from Ambetter's machine-readable provider files (the CMS "provider_urls" listed in
https://api.centene.com/ambetter/reference/cms-data-index.json). Only providers with a North Carolina address that are
in network on at least one Ambetter of North Carolina 2027 plan (HIOS plan ID with "NC") are kept, with their NC addresses.
Each record: t (INDIVIDUAL/FACILITY), npi, n (name parts), fn (facility name), sp (specialties or facility types),
acc (accepting new patients), ad ([address, address_2, city, zip, phone]), pl (plan ids|tier), lu (last_updated_on).
The meta block gives the retrieval date. To refresh: re-run the Chrome pull (see the notes in this file's git history),
replace ambetter_nc.json.gz, and rebuild.
"""
import gzip, html, json, os, re
from collections import defaultdict
from fbsite import *

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "ambetter_nc.json.gz")

CARRIERS = [
    dict(slug="ambetter", name="Ambetter", full="Ambetter of North Carolina (Ambetter Health)", file=SRC,
         caution='Ambetter sells different networks in different parts of the state (for example plans "with Atrium Health" around Charlotte), so a provider listed here may be in network on some Ambetter plans and not others. Always confirm a provider on the plan you are choosing in HealthCare.gov\'s lookup or <a href="https://guide.ambetterhealth.com/" target="_blank" rel="noopener">Ambetter\'s provider search</a> before you enroll, and call the office to confirm they accept Ambetter and new patients.'),
    dict(slug="blue-cross-nc", name="Blue Cross NC", full="Blue Cross and Blue Shield of North Carolina (Blue Cross NC)",
         file=os.path.join(HERE, "bcbsnc_nc.json.gz"),
         caution='Blue Cross NC\'s 2027 Marketplace plans use different networks: Blue Advantage (PPO, nationwide doctors), Blue Value (POS), Blue Care (HMO), and the smaller Blue Home and Blue Local networks built around one health system (Atrium Health, Cone Health, Novant Health or UNC Health Alliance). The Networks column shows which of these each provider is in. A provider in Blue Advantage may not be in Blue Home, so match the network to the plan you are choosing, confirm in HealthCare.gov\'s lookup or <a href="https://healthnav.bcbsnc.com/" target="_blank" rel="noopener">Blue Cross NC\'s provider search</a>, and call the office before you enroll.'),
    dict(slug="unitedhealthcare", name="UnitedHealthcare", full="UnitedHealthcare of North Carolina (UHC)",
         file=[os.path.join(HERE, "uhc_nc.json.gz"), os.path.join(HERE, "uhc_pharmacies_nc.json.gz")],
         caution='UnitedHealthcare lists these providers as in network on at least one of its 2027 North Carolina Marketplace plans; its plans do not require referrals. UnitedHealthcare may not sell Marketplace plans in every North Carolina county, so check your county guide to see whether it does in yours, confirm the provider on that plan in HealthCare.gov\'s lookup or <a href="https://www.uhc.com/find-a-doctor" target="_blank" rel="noopener">UnitedHealthcare\'s provider search</a>, and call the office before you enroll.'),
    dict(slug="amerihealth-caritas-next", name="AmeriHealth Caritas Next", full="AmeriHealth Caritas Next (AmeriHealth Caritas North Carolina)",
         file=os.path.join(HERE, "amerihealth_nc.json.gz"),
         caution='AmeriHealth Caritas Next lists these providers as in network on at least one of its 2027 North Carolina Marketplace plans. AmeriHealth Caritas Next may not sell Marketplace plans in every North Carolina county, so check your county guide to see whether it does in yours, confirm the provider on that plan in HealthCare.gov\'s lookup or <a href="https://www.amerihealthcaritasnext.com/" target="_blank" rel="noopener">AmeriHealth Caritas Next\'s website</a> (Find a Provider), and call the office before you enroll.'),
    dict(slug="oscar", name="Oscar", full="Oscar Health Plan of North Carolina (Oscar)",
         file=os.path.join(HERE, "oscar_nc.json.gz"), use_nets=False,
         caution='Oscar lists these providers as in network on at least one of its 2027 North Carolina Marketplace plans. Oscar sells two kinds of NC plans: its standard plans and plans "with Atrium Health". Oscar\'s files list every provider here for both kinds, so if a particular hospital system matters to you, confirm the provider on the exact plan in HealthCare.gov\'s lookup or <a href="https://www.hioscar.com/" target="_blank" rel="noopener">Oscar\'s website</a> (Find a doctor). Oscar may not sell Marketplace plans in every North Carolina county, so check your county guide, and call the office before you enroll.'),
]

ZIPS = json.load(open(os.path.join(HERE, "nc_zips.json"), encoding="utf-8"))
ZIP2COUNTY = {z: county for county, rows in ZIPS.items() for z, _town in rows}


def slugify(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def nice_date(iso):
    import datetime
    d = datetime.date.fromisoformat(iso)
    return d.strftime("%B ") + str(d.day) + d.strftime(", %Y")


SMALL = {"and", "of", "the", "for", "at", "in", "on", "by", "to", "de", "la"}
KEEP_UP = {"LLC", "PA", "PC", "PLLC", "MD", "DO", "NP", "PA-C", "DDS", "OD", "DPM", "CVS", "UNC", "ECU", "II", "III", "IV",
           "LCSW", "LPC", "LMFT", "CRNA", "FNP", "ANP", "DNP", "PT", "OT", "DC", "INC", "NC", "USA", "ER", "ENT", "OB/GYN", "OBGYN"}


def tidy(s):
    """Title-case ALL-CAPS text from the files, keeping abbreviations."""
    if not s:
        return ""
    s = " ".join(str(s).split())
    if s != s.upper():
        return s
    out = []
    for i, w in enumerate(s.split(" ")):
        core = w.strip(",.()#")
        if core.upper() in KEEP_UP or any(ch.isdigit() for ch in core) and len(core) <= 4:
            out.append(w)
        elif i and core.lower() in SMALL:
            out.append(w.lower())
        else:
            out.append("-".join(p[:1].upper() + p[1:].lower() for p in w.split("-")))
    return " ".join(out)


# Facility types in Ambetter's files, spelled out
FAC_TYPES = {"FQHC": "Federally Qualified Health Center (FQHC)", "ANCILLARY": "Ancillary services (labs, dialysis, home health, therapy)",
             "PHARMACY": "Pharmacy", "DENTAL": "Dental", "CLINIC": "Clinic", "HOSPITAL": "Hospital", "URGENT CARE": "Urgent care",
             "RHC": "Rural Health Clinic (RHC)", "ASC": "Ambulatory Surgery Center (ASC)", "SNF": "Skilled Nursing Facility (SNF)"}


def person_name(n):
    if isinstance(n, dict):
        first, mid, last, suf = (tidy(n.get(k, "")) for k in ("first", "middle", "last", "suffix"))
        mid = (mid[0] + ".") if len(mid) == 1 else mid
        return " ".join(x for x in (first, mid, last, suf) if x)
    return tidy(n)


def phone(p):
    d = re.sub(r"\D", "", p or "")
    return f"({d[:3]}) {d[3:6]}-{d[6:10]}" if len(d) == 10 else (p or "")


def addr_line(a, county=None):
    street, street2, city, z, ph = (a + ["", "", "", "", ""])[:5]
    parts = [tidy(street)]
    if street2:
        parts.append(tidy(street2))
    line = ", ".join(p for p in parts if p) + f", {tidy(city)}, NC {str(z)[:5]}"
    if county:
        line += f" ({county} Co.)"
    if ph:
        line += f" &middot; {phone(ph)}"
    return line


def load(c):
    files = c["file"] if isinstance(c["file"], list) else [c["file"]]
    meta, provs = None, []
    for fn in files:
        if not os.path.exists(fn):
            continue
        with gzip.open(fn, "rt", encoding="utf-8") as f:
            d = json.load(f)
        meta = meta or d["meta"]
        provs += d["providers"]
    return meta, provs


def build_carrier(c):
    meta, provs = load(c)
    retrieved = meta["retrieved"]
    from collections import Counter
    _lus = Counter(p.get("lu") for p in provs if p.get("lu"))
    data_date = _lus.most_common(1)[0][0] if _lus else retrieved  # the date most of the records carry
    by_spec = defaultdict(list)
    cstat = defaultdict(lambda: {"total": 0, "sp": defaultdict(int)})
    for p in provs:
        t = p.get("t")
        is_fac = t in ("FACILITY", "GROUP") or not p.get("n")
        if t == "GROUP" or (not p.get("fn") and p.get("g") and not p.get("n")):
            name = tidy(p.get("g") or p.get("fn"))
            default_sp = "Medical group or practice"
        elif is_fac:
            name = tidy(p.get("fn"))
            default_sp = "Other facility"
        else:
            name = person_name(p.get("n"))
            nn = p.get("n") if isinstance(p.get("n"), dict) else {}
            sk = (tidy(nn.get("last", "")) + " " + tidy(nn.get("first", ""))).strip().lower() or name.lower()
            default_sp = "Specialty not listed"
        if not name:
            continue
        sp = sorted({FAC_TYPES.get(str(s).upper(), tidy(s)) for s in (p.get("sp") or []) if s}) or [default_sp]
        # "Physician Assistant" next to "Physician Assistant: Medical" says nothing new
        sp = [s for s in sp if not any(o != s and o.startswith(s + ":") for o in sp)]
        seen, lines = set(), []
        for a in p["ad"]:
            l = addr_line(a, ZIP2COUNTY.get(str(a[3])[:5]))
            if l not in seen:
                seen.add(l)
                lines.append(l)
        if is_fac:
            sk = name.lower()
        row_cty = sorted({ZIP2COUNTY.get(str(a[3])[:5]) for a in p["ad"]} - {None})
        row = dict(cty=row_cty, adr=p["ad"][:3], sk=re.sub(r"^[^a-z0-9]+", "", sk) or sk, fac=is_fac, name=name, sp=sp, lines=lines, acc=(p.get("acc") or "").lower(), nets=p.get("nets") or [])
        for s in sp:
            by_spec[s].append(row)
        # county stats for the county guides: providers with at least one office in the county
        for cty in {ZIP2COUNTY.get(str(a[3])[:5]) for a in p["ad"]} - {None}:
            cstat[cty]["total"] += 1
            for s in sp:
                cstat[cty]["sp"][s] += 1
    root = f"/providers/{c['slug']}/"
    crumbs0 = [("/", "Home"), ("/providers/", "Providers")]
    upd_h = nice_date(data_date)
    ret_h = nice_date(retrieved)
    data_line = f"Provider data: {c['name']}'s machine-readable provider files"
    total = len(provs)
    specs = sorted(by_spec, key=str.lower)
    slugs = {}
    for s in specs:
        base = slugify(s) or "other"
        sl, i = base, 2
        while sl in slugs.values():
            sl, i = f"{base}-{i}", i + 1
        slugs[s] = sl
    fac_specs = [s for s in specs if all(r["fac"] for r in by_spec[s])]
    clin_specs = [s for s in specs if s not in fac_specs]
    updated_box = f'<p class="pv-updated"><strong>Last updated {upd_h}</strong> (the date of {c["name"]}\'s provider files; we downloaded them {ret_h}). {c["name"]} updates its files regularly, and so do we.</p>'
    caution = c["caution"]
    if c.get("use_nets") is False:
        for p in provs:
            p["nets"] = []
    has_nets = any(p.get("nets") for p in provs)
    netc = defaultdict(int)
    for p in provs:
        for nn in p.get("nets") or []:
            netc[nn] += 1
    net_html = ("<h2 id=\"networks\">Providers in each network</h2><ul>" + "".join(f"<li><strong>{html.escape(k)}</strong>: {v:,} providers</li>" for k, v in sorted(netc.items(), key=lambda x: -x[1])) + "</ul>") if has_nets else ""

    # ---------- carrier index: list of specialties ----------
    def spec_list(ss):
        return '<ul class="pv-counties">' + "".join(f'<li><a href="{root}{slugs[s]}/">{html.escape(s)}</a> <span class="pv-count">{len(by_spec[s]):,}</span></li>' for s in ss) + "</ul>"
    body = f"""
<h1>{c['name']} doctors and facilities in North Carolina, by specialty (2027)</h1>
{byline(updated=ret_h, data=data_line)}
{updated_box}
<p class="lede">Every doctor, clinician, hospital, pharmacy and other facility that {c['full']} lists as in network on at least one of its 2027 North Carolina Marketplace plans: {total:,} providers in {len(specs)} specialties and facility types. Pick a specialty to see each provider's name and every North Carolina address.</p>
<p>{caution}</p>
{net_html}
<h2 id="clinicians">Doctors and other clinicians</h2>
{spec_list(clin_specs)}
<h2 id="facilities">Hospitals, practices, pharmacies and other facilities</h2>
{spec_list(fac_specs)}
{cta("Check your doctors against every plan", "Our Covanu tool checks your doctors and medications against every Marketplace plan in your county, with your subsidy applied. Or book a call and we'll check them for you. Our help is free.")}
"""
    page(root, f"{c['name']} NC Provider Directory by Specialty (2027) | Fact-Based Healthcare Decisions",
         f"Every doctor, clinic, hospital and pharmacy in network with {c['name']}'s 2027 North Carolina Marketplace plans, by specialty: {total:,} providers with names and addresses. Last updated {upd_h}.",
         "/providers/", crumbs0 + [(None, c["name"])], body, date=retrieved, modified=data_date)

    # ---------- one page per specialty (big ones split by letter) ----------
    MAX_ROWS = 1200
    all_pages = []
    for s in specs:
        rows = sorted(by_spec[s], key=lambda r: (r["sk"], r["name"].lower()))
        ncounty = len(set(re.findall(r"\(([A-Za-z .]+) Co\.\)", " ".join(l for r in rows for l in r["lines"]))))
        cc = defaultdict(int)
        for r in rows:
            for cty in r["cty"]:
                cc[cty] += 1
        topc = sorted(cc.items(), key=lambda x: (-x[1], x[0]))[:5]
        facts = []
        if topc:
            facts.append("Most offices are in " + ", ".join(f'<a href="/counties/{slugify(k)}/">{k}</a> ({n:,})' for k, n in topc[:-1]) + (", and " if len(topc) > 2 else (" and " if len(topc) == 2 else "")) + (f'<a href="/counties/{slugify(topc[-1][0])}/">{topc[-1][0]}</a> ({topc[-1][1]:,})' if len(topc) > 1 else f'<a href="/counties/{slugify(topc[0][0])}/">{topc[0][0]}</a> ({topc[0][1]:,})') + " counties.")
            missing = 100 - len(cc)
            if missing > 0:
                facts.append(f"{missing} of North Carolina's 100 counties have no {html.escape(s)} office on this list.")
            else:
                facts.append("Every North Carolina county has at least one on this list.")
        with_acc = [r for r in rows if r["acc"]]
        if len(with_acc) >= max(5, len(rows) // 2):
            yes = sum(1 for r in with_acc if "not" not in r["acc"])
            facts.append(f"{c['name']} marks {round(100 * yes / len(with_acc))}% of them as accepting new patients.")
        if has_nets:
            nc_ = defaultdict(int)
            for r in rows:
                for nn in r["nets"]:
                    nc_[nn] += 1
            small = [(k, v) for k, v in nc_.items() if not k.startswith(("Blue Advantage", "Blue Care", "Blue Value"))]
            if small:
                facts.append("In the smaller networks: " + ", ".join(f"{html.escape(k)} {round(100 * v / len(rows))}%" for k, v in sorted(small, key=lambda x: -x[1])) + ".")
        multi_addr = sum(1 for r in rows if len(r["lines"]) > 1)
        if multi_addr:
            facts.append(f"{multi_addr:,} list more than one North Carolina office.")
        facts_html = f'<p class="pv-facts"><strong>At a glance:</strong> {" ".join(facts)}</p>' if facts else ""
        # parts: consecutive first letters, each part at most MAX_ROWS rows (a single letter may exceed it)
        by_letter = defaultdict(list)
        for r in rows:
            ch = r["sk"][:1].upper()
            by_letter[ch if ch.isalpha() else "#"].append(r)
        parts, cur, cur_letters = [], [], []
        for ch in sorted(by_letter, key=lambda x: (x == "#", x)):
            wt = lambda rs: sum(len(r["lines"]) + 1 for r in rs)  # page size grows with address lines, not just rows
            if cur and wt(cur) + wt(by_letter[ch]) > MAX_ROWS * 2:
                parts.append((cur_letters, cur))
                cur, cur_letters = [], []
            cur += by_letter[ch]
            cur_letters.append(ch)
        if cur:
            parts.append((cur_letters, cur))
        base = f"{root}{slugs[s]}/"
        meta = []
        for k, (letters, prow) in enumerate(parts):
            lab = letters[0] if len(letters) == 1 else f"{letters[0]}–{letters[-1]}"
            slug_part = "" if k == 0 else (letters[0] if len(letters) == 1 else f"{letters[0]}-{letters[-1]}").lower().replace("#", "other") + "/"
            meta.append((lab, base + slug_part, prow, slug_part))
        for k, (lab, url, prow, slug_part) in enumerate(meta):
            out = ['<div class="table-wrap"><table class="data pv-table' + (' pv-nets' if has_nets else '') + '"><thead><tr><th>Specialty</th><th>Name</th>' + ('<th>Networks</th>' if has_nets else '') + '<th>Addresses</th></tr></thead><tbody>']
            for r in prow:
                extra = ' <span class="pv-note">not accepting new patients</span>' if r["acc"] and "not" in r["acc"] else ""
                nets_td = f'<td>{"<br>".join(html.escape(x) for x in r["nets"])}</td>' if has_nets else ""
                out.append(f'<tr><td>{html.escape(", ".join(r["sp"]))}</td><td>{html.escape(r["name"])}{extra}</td>{nets_td}<td>{"<br>".join(r["lines"])}</td></tr>')
            out.append("</tbody></table></div>")
            multi = len(meta) > 1
            pager = ""
            if multi:
                links = " ".join((f'<strong>{l}</strong>' if i2 == k else f'<a href="{u}">{l}</a>') + f' <span class="pv-count">({len(pr):,})</span>' for i2, (l, u, pr, _) in enumerate(meta))
                pager = f'<p class="pv-pager">Names {links}</p>'
            sort_note = " Doctors and clinicians are sorted by last name." if any(not r["fac"] for r in rows) else ""
            part_txt = f" This page lists names {lab} ({len(prow):,} providers); use the letter links to see the rest." if multi else ""
            h1_extra = f" ({lab})" if multi else ""
            body = f"""
<h1>{html.escape(s)}: {c['name']} in-network providers in North Carolina (2027){h1_extra}</h1>
{byline(updated=ret_h, data=data_line)}
{updated_box}
<p class="lede">{len(rows):,} {html.escape(s)} providers with addresses in {ncounty} North Carolina {"county" if ncounty == 1 else "counties"} are in network on at least one {c['full']} 2027 Marketplace plan. Each row shows every North Carolina address {c['name']} lists for that provider, with its county.{sort_note}{part_txt}</p>
{facts_html}
<p>{caution}</p>
{pager}
<p><label class="pv-filter">Search this page: <input type="search" id="pv-q" placeholder="{'Name, network, town, county or ZIP' if has_nets else 'Name, town, county or ZIP'}"></label></p>
{"".join(out)}
<p class="pv-empty" id="pv-none">No providers on this page match your search.</p>
{pager}
<p><a href="{root}">&larr; All {c['name']} specialties</a></p>
<script>
(function(){{var q=document.getElementById("pv-q");if(!q)return;var rows=[].slice.call(document.querySelectorAll(".pv-table tbody tr"));
q.addEventListener("input",function(){{var v=q.value.toLowerCase().trim();var n=0;rows.forEach(function(r){{var ok=!v||r.textContent.toLowerCase().indexOf(v)>=0;r.style.display=ok?"":"none";if(ok)n++;}});document.getElementById("pv-none").style.display=n?"none":"block";}});}})();
</script>
{cta("Is your doctor in network on the plan you're choosing?", "Our Covanu tool checks your doctors and medications against every Marketplace plan in your county, with your subsidy applied. Or book a call and we'll check them for you. Our help is free.")}
"""
            t_extra = f" ({lab})" if multi else ""
            crumbs = crumbs0 + [(root, c["name"])] + ([(base, s), (None, f"Names {lab}")] if multi and k else [(None, s)])
            items = []
            for i2, r in enumerate(prow[:50], 1):
                it = {"@type": "MedicalOrganization" if r["fac"] else "Physician", "name": r["name"]}
                adrs = [{"@type": "PostalAddress", "streetAddress": ", ".join(x for x in [tidy(a[0]), tidy(a[1])] if x),
                         "addressLocality": tidy(a[2]), "addressRegion": "NC", "postalCode": str(a[3])[:5]} for a in r["adr"]]
                if adrs:
                    it["address"] = adrs if len(adrs) > 1 else adrs[0]
                ph = phone(r["adr"][0][4]) if r["adr"] and len(r["adr"][0]) > 4 and r["adr"][0][4] else ""
                if ph:
                    it["telephone"] = ph
                items.append({"@type": "ListItem", "position": i2, "item": it})
            ld_list = {"@context": "https://schema.org", "@type": "ItemList",
                       "name": f"{s}: {c['name']} in-network providers in North Carolina (2027){t_extra}",
                       "numberOfItems": len(prow), "itemListElement": items}
            page(url, f"{s} in Network with {c['name'] if c['name'].endswith(' NC') else c['name'] + ' NC'} (2027){t_extra} | Fact-Based Healthcare Decisions",
                 f"{len(rows):,} {s} providers in North Carolina in network with {c['name']} 2027 Marketplace plans, with every address and county{', names ' + lab if multi else ''}. Last updated {upd_h}.",
                 "/providers/", crumbs, body, date=retrieved, modified=data_date, extra_ld=[ld_list])
            all_pages.append(slugs[s] + "/" + slug_part.rstrip("/") if slug_part else slugs[s])
    print(c["name"], "providers:", total, "specialties:", len(specs))
    COUNTY_STATS[c["slug"]] = {k: {"total": v["total"], "top": [[sp_, slugs[sp_], n] for sp_, n in sorted(v["sp"].items(), key=lambda x: -x[1]) if not all(r["fac"] for r in by_spec[sp_])][:6]}
                               for k, v in cstat.items()}
    return dict(slug=c["slug"], name=c["name"], total=total, upd=data_date, upd_h=upd_h,
                pages=all_pages)


COUNTY_STATS = {}
RESULTS = [build_carrier(c) for c in CARRIERS if os.path.exists(c["file"][0] if isinstance(c["file"], list) else c["file"])]

# ---------- /providers/ ----------
items = "".join(
    f'<div class="card"><h3><a href="/providers/{r["slug"]}/">{r["name"]}</a></h3><p>{r["total"]:,} North Carolina doctors, clinicians and facilities in network on {r["name"]}\'s 2027 Marketplace plans, by specialty. Last updated {r["upd_h"]}.</p><a class="more" href="/providers/{r["slug"]}/">See {r["name"]} providers &rarr;</a></div>'
    for r in RESULTS)
body = f"""
<h1>North Carolina provider directories by insurer (2027)</h1>
{byline(data="Provider data: each insurer's machine-readable provider files")}
<p class="lede">Which doctors, hospitals and pharmacies are in network with each North Carolina Marketplace insurer, specialty by specialty, from the files the insurers publish under federal rules. Each page shows the date its data was last updated.</p>
<div class="card-grid">{items}</div>

{cta()}
"""
page("/providers/", "NC Health Insurance Provider Directories by Insurer (2027) | Fact-Based Healthcare Decisions",
     "In-network doctors, hospitals and pharmacies for North Carolina 2027 Marketplace insurers, by specialty, from the insurers' own provider files.",
     "/providers/", [("/", "Home"), (None, "Providers")], body)

with open(os.path.join(HERE, "providers_index.json"), "w", encoding="utf-8") as f:
    json.dump(RESULTS, f)
with open(os.path.join(HERE, "providers_county.json"), "w", encoding="utf-8") as f:
    json.dump({"carriers": {r["slug"]: {"name": r["name"], "upd_h": r["upd_h"]} for r in RESULTS}, "stats": COUNTY_STATS}, f)
