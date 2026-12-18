"""Tell Bing (and the other IndexNow search engines) which pages changed, right after a publish.

  python indexnow.py                 pages changed in the last commit
  python indexnow.py --since abc123  pages changed since commit abc123
  python indexnow.py --all           every page in sitemap.xml

Run it from _site-src about a minute after `git push`, once Netlify has deployed (the pages must be live).
The key file 2132b1bcdb069a2546dc365a910706f7.txt in the site root proves the site is ours; it is public by design.
"""
import json, os, re, subprocess, sys, urllib.request

BASE = "https://factbasedhealthcaredecisions.com"
KEY = "2132b1bcdb069a2546dc365a910706f7"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def from_sitemap():
    return re.findall(r"<loc>([^<]+)</loc>", open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read())


def from_git(since):
    files = subprocess.run(["git", "diff", "--name-only", since, "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    urls = []
    for f in files:
        if not f.endswith(".html") or f.startswith("_site-src/") or f == "404.html":
            continue
        path = "/" + f[: -len("index.html")] if f.endswith("index.html") else "/" + f
        urls.append(BASE + path)
    live = set(from_sitemap())
    return [u for u in urls if u in live or u.endswith(".html")]


def ping(urls):
    if not urls:
        print("No changed pages.")
        return
    for i in range(0, len(urls), 10000):
        body = json.dumps({"host": BASE.split("//")[1], "key": KEY, "keyLocation": f"{BASE}/{KEY}.txt", "urlList": urls[i:i + 10000]}).encode()
        req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, headers={"Content-Type": "application/json; charset=utf-8"})
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"IndexNow: {r.status} for {len(urls[i:i + 10000])} pages (200 or 202 means accepted)")


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--all" in a:
        urls = from_sitemap()
    elif "--since" in a:
        urls = from_git(a[a.index("--since") + 1])
    else:
        urls = from_git("HEAD~1")
    ping(urls)
