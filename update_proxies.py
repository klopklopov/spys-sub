import base64
import requests

COUNTRIES = ["FI", "SE", "EE", "NO"]
proxies = set()

host = ".".join(["raw", "githubusercontent", "com"])

for code in COUNTRIES:
    url = f"https://{host}/proxifly/free-proxy-list/main/proxies/countries/{code}/data.txt"
    try:
        r = requests.get(url, timeout=15)
        if r.status_code == 200:
            for line in r.text.splitlines():
                line = line.strip()
                if "://" in line:
                    ip = line.split("://")[1].split(":")[0]
                    proto = line.split("://")[0].upper()
                    proxies.add(f"{line}#{code}_{proto}_{ip}")
    except Exception as e:
        print(f"Error {code}: {e}")

sorted_list = sorted(proxies)
raw_text = "\n".join(sorted_list)
b64_sub = base64.b64encode(raw_text.encode("utf-8")).decode("utf-8")

with open("sub.txt", "w", encoding="utf-8") as f:
    f.write(b64_sub)

print("SAVED_COUNT:", len(sorted_list))
