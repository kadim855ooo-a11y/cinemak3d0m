import requests, json, os, sys
from urllib.parse import urljoin
from bs4 import BeautifulSoup

URL = "https://scenecinemas.com/english/cfc"
TOKEN = os.environ["TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
FILE = "seen.json"

r = requests.get(URL, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
html = r.text
print(r.status_code, r.url, len(html), html.count("movie-details"))
soup = BeautifulSoup(html, "html.parser")

movies = {}
for a in soup.select('a[href*="/movie-details/"]'):
    name = a.get("title") or a.get_text(strip=True)
    if name:
        movies[a["href"]] = name

print("لقيت", len(movies), "فيلم")

# من هنا التكملة
def send(text):
    r = requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data={"chat_id": CHAT_ID, "text": text},
        timeout=20,
    )
    if not r.ok:
        sys.exit("فشل الإرسال: " + r.text)

if not movies:
    sys.exit("ما لقيت أي فيلم")

first_run = not os.path.exists(FILE)
seen = []
if not first_run:
    with open(FILE, encoding="utf-8") as f:
        seen = json.load(f)

if first_run:
    send(f"البوت اشتغل ✅ لقيت {len(movies)} فيلم")
else:
    for link, name in movies.items():
        if link not in seen:
            send(f"🎬 فيلم جديد: {name}\n{urljoin(URL, link)}")

with open(FILE, "w", encoding="utf-8") as f:
    json.dump(sorted(set(seen) | set(movies)), f, ensure_ascii=False)
