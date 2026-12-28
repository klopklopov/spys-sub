import re
import time
import base64
import requests

URLS = [
    "https://spys.one",  # Финляндия
    "https://spys.one",  # Швеция
    "https://spys.one",  # Эстония
    "https://spys.one"   # Норвегия
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def parse_spys(url):
    resp = requests.post(url, data={"xpp": "5", "xf1": "0", "xf2": "0", "xf4": "0", "xf5": "0"}, headers=HEADERS, timeout=20)
    html = resp.text

    raw_vars = re.findall(r'([a-z0-9]+)=([0-9\^]+);', html)
    vars_dict = {}
    for name, expr in raw_vars:
        val = 0
        for p in expr.split('^'):
            val ^= int(p)
        vars_dict[name] = val

    proxies = []
    rows = re.findall(r'<tr class=spy1x.*?</tr>', html, re.DOTALL)
    for row in rows:
        ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)<script.*?\+\((.*?)\)\)</script>', row)
        proto_match = re.search(r'>(HTTP|HTTPS|SOCKS4|SOCKS5)<', row)
        
        if ip_match and proto_match and vars_dict:
            ip = ip_match.group(1)
            port_expr = ip_match.group(2)
            proto = proto_match.group(1).lower()

            port_digits = ""
            for token in re.findall(r'\(([a-z0-9\^]+)\)', port_expr):
                digit = 0
                for sp in token.split('^'):
                    digit ^= vars_dict.get(sp, int(sp) if sp.isdigit() else 0)
                port_digits += str(digit)

            if port_digits.isdigit():
                prefix = "socks5" if "socks5" in proto else ("socks4" if "socks4" in proto else "http")
                country = url.strip('/').split('/')[-1]
                proxies.append(f"{prefix}://{ip}:{port_digits}#{country}_{proto.upper()}_{ip}")

    return proxies

all_proxies = []
for u in URLS:
    try:
        all_proxies.extend(parse_spys(u))
        time.sleep(3)
    except Exception as e:
        print(f"Ошибка {u}: {e}")

unique_proxies = list(set(all_proxies))
raw_text = "\n".join(unique_proxies)
b64_sub = base64.b64encode(raw_text.encode("utf-8")).decode("utf-8")

with open("sub.txt", "w", encoding="utf-8") as f:
    f.write(b64_sub)

print(f"Сохранено прокси: {len(unique_proxies)}")
