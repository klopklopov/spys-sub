import re
import time
import base64
import cloudscraper
import requests

COUNTRIES = ["FI", "SE", "EE", "NO"]

def unpack_js(html):
    m = re.search(r"eval\(function\(p,a,c,k,e,d\)\{.*?\}\('(.*?)',(\d+),(\d+),'(.*?)'\.split\('\|'\)", html)
    if not m:
        return html
    p, a, c, k = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4).split('|')
    def base_n(num, b):
        chars = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
        res = ""
        while num > 0:
            res = chars[num % b] + res
            num //= b
        return res or "0"
    for i in range(c - 1, -1, -1):
        if i < len(k) and k[i]:
            p = re.sub(r'\b' + base_n(i, a) + r'\b', k[i], p)
    return p

def fetch_spys(country):
    url = f"https://spys.one{country}/"
    scraper = cloudscraper.create_scraper()
    resp = scraper.post(url, data={"xpp": "5", "xf1": "0", "xf2": "0", "xf4": "0", "xf5": "0"}, timeout=20)
    html = resp.text
    unpacked = unpack_js(html)

    vars_dict = {}
    for name, expr in re.findall(r'([a-z0-9]+)=([0-9\^]+);', unpacked):
        val = 0
        for p in expr.split('^'):
            val ^= int(p)
        vars_dict[name] = val

    found = []
    for row in re.findall(r'<tr class=spy1x.*?</tr>', html, re.DOTALL):
        ip_m = re.search(r'(\d+\.\d+\.\d+\.\d+)<script.*?\+\((.*?)\)\)</script>', row)
        pr_m = re.search(r'>(HTTP|HTTPS|SOCKS4|SOCKS5)<', row)
        if ip_m and pr_m and vars_dict:
            ip = ip_m.group(1)
            proto = pr_m.group(1).lower()
            digits = ""
            for token in re.findall(r'\(([a-z0-9\^]+)\)', ip_m.group(2)):
                d = 0
                for sp in token.split('^'):
                    d ^= vars_dict.get(sp, int(sp) if sp.isdigit() else 0)
                digits += str(d)
            if digits.isdigit():
                prefix = "socks5" if "socks5" in proto else ("socks4" if "socks4" in proto else "http")
                found.append(f"{prefix}://{ip}:{digits}#{country}_{proto.upper()}_{ip}")
    return found

def fetch_github_pool():
    found = []
    url = "https://githubusercontent.com"
    data = requests.get(url, timeout=20).json()
    for item in data:
        iso = item.get("geolocation", {}).get("country", {}).get("iso_code", "")
        if iso in COUNTRIES:
            proto = item.get("protocol", "http").lower()
            host = item.get("host")
            port = item.get("port")
            if host and port:
                found.append(f"{proto}://{host}:{port}#{iso}_{proto.upper()}_{host}")
    return found

all_proxies = []

for code in COUNTRIES:
    try:
        items = fetch_spys(code)
        print(f"Spys.one {code}: {len(items)}")
        all_proxies.extend(items)
        time.sleep(2)
    except Exception as e:
        print(f"Spys.one {code} пропущен: {e}")

try:
    pool_items = fetch_github_pool()
    print(f"Резервный пул (FI/SE/EE/NO): {len(pool_items)}")
    all_proxies.extend(pool_items)
except Exception as e:
    print(f"Ошибка резервного пула: {e}")

unique_proxies = sorted(set(all_proxies))
raw_text = "\n".join(unique_proxies)
b64_sub = base64.b64encode(raw_text.encode("utf-8")).decode("utf-8")

with open("sub.txt", "w", encoding="utf-8") as f:
    f.write(b64_sub)

print(f"Итого сохранено в подписку: {len(unique_proxies)}")
