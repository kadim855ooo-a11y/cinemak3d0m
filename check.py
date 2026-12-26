import requests, json, os, sys, re

URL = "https://scenecinemas.com/english/cfc"
TOKEN = os.environ["TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
FILE = "seen.json"

r = requests.get(URL, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
html = r.text.replace("\\/", "/")
print(r.status_code, r.url, len(html), html.count("movie-details"))

movies = {}
for page in re.findall(r'movie-details/([\w\-]+(?:\.html)?)', html):
    name = page.replace(".html", "").replace("-", " ").replace("_", " ").title()
    movies[URL + "/movie-details/" + page] = name

print("لقيت", len(movies), "فيلم")

def send(text):
    res = requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data={"chat_id": CHAT_ID, "text": text},
        timeout=20,
    )
    if not res.ok:
        sys.exit("فشل الإرسال: " + res.text)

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
            send(f"🎬 فيلم جديد: {name}\n{link}")

with open(FILE, "w", encoding="utf-8") as f:
    json.dump(sorted(set(seen) | set(movies)), f, ensure_ascii=False)
