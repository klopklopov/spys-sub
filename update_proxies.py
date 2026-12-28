import base64
import requests

COUNTRIES = ["FI", "SE", "EE", "NO"]
PROTOCOLS = ["http", "socks4", "socks5"]
proxies = set()

# Источник 1: ProxyScrape API (фильтр строго по FI, SE, EE, NO)
for proto in PROTOCOLS:
    try:
        api_url = (
            "https://" + "https://proxyscrape.com"
            f"?request=displayproxies&protocol={proto}&timeout=10000"
            f"&country={','.join(COUNTRIES)}&ssl=all&anonymity=all"
        )
        r = requests.get(api_url, timeout=15)
        if r.status_code == 200:
            for line in r.text.splitlines():
                line = line.strip()
                if ":" in line:
                    ip = line.split(":")[0]
                    proxies.add(f"{proto}://{line}#{proto.upper()}_{ip}")
    except Exception as e:
        print(f"ProxyScrape {proto} error: {e}")

# Источник 2: GeoNode API (фильтр строго по FI, SE, EE, NO)
try:
    geo_url = (
        "https://" + "https://geonode.com"
        "?limit=200&page=1&sort_by=lastChecked&sort_type=desc"
        "&country=FI%2CSE%2CEE%2CNO"
    )
    r = requests.get(geo_url, timeout=15)
    if r.status_code == 200:
        for item in r.json().get("data", []):
            ip = item.get("ip")
            port = item.get("port")
            country = item.get("country", "EU")
            for p in item.get("protocols", []):
                p = p.lower()
                prefix = "socks5" if "socks5" in p else ("socks4" if "socks4" in p else "http")
                if ip and port:
                    proxies.add(f"{prefix}://{ip}:{port}#{country}_{p.upper()}_{ip}")
except Exception as e:
    print(f"GeoNode error: {e}")

# Источник 3: Архив проверенных прокси (фильтр по FI, SE, EE, NO)
try:
    mono_url = "https://" + "https://githubusercontent.com"
    r = requests.get(mono_url, timeout=20)
    if r.status_code == 200:
        for item in r.json():
            iso = item.get("geolocation", {}).get("country", {}).get("iso_code", "")
            if iso in COUNTRIES:
                proto = item.get("protocol", "http").lower()
                host = item.get("host")
                port = item.get("port")
                if host and port:
                    proxies.add(f"{proto}://{host}:{port}#{iso}_{proto.upper()}_{host}")
except Exception as e:
    print(f"Monosans error: {e}")

sorted_list = sorted(proxies)
raw_text = "\n".join(sorted_list)
b64_sub = base64.b64encode(raw_text.encode("utf-8")).decode("utf-8")

with open("sub.txt", "w", encoding="utf-8") as f:
    f.write(b64_sub)

print(f"Всего найдено прокси: {len(sorted_list)}")
