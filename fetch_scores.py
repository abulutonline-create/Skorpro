import urllib.request
import json

leagues = {
    "tur.1": "Süper Lig",
    "uefa.champions": "Şampiyonlar Ligi",
    "eng.1": "Premier Lig",
    "esp.1": "La Liga",
    "ita.1": "Serie A",
    "ger.1": "Bundesliga"
}

all_data = {}
headers = {'User-Agent': 'Mozilla/5.0'}

for code in leagues:
    try:
        url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{code}/scoreboard"
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=10) as res:
            raw = json.loads(res.read().decode())
            events = []
            for ev in raw.get("events", []):
                comp = ev["competitions"][0]
                home = next(c for c in comp["competitors"] if c["homeAway"] == "home")
                away = next(c for c in comp["competitors"] if c["homeAway"] == "away")
                
                # Maç detayını (istatistik ve kadro) çek
                detail_url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{code}/summary?event={ev['id']}"
                stats, rosters = [], []
                try:
                    d_req = urllib.request.Request(detail_url, headers=headers)
                    with urllib.request.urlopen(d_req, timeout=10) as d_res:
                        d_raw = json.loads(d_res.read().decode())
                        stats = d_raw.get("boxscore", {}).get("teams", [])
                        rosters = d_raw.get("rosters", [])
                except:
                    pass

                events.append({
                    "id": ev["id"],
                    "date": ev["date"],
                    "state": ev["status"]["type"]["state"],
                    "clock": ev["status"]["displayClock"],
                    "home": {
                        "name": home["team"].get("shortDisplayName", home["team"]["displayName"]),
                        "logo": home["team"].get("logo", ""),
                        "score": home.get("score", "-")
                    },
                    "away": {
                        "name": away["team"].get("shortDisplayName", away["team"]["displayName"]),
                        "logo": away["team"].get("logo", ""),
                        "score": away.get("score", "-")
                    },
                    "stats": stats,
                    "rosters": rosters
                })
            all_data[code] = events
    except Exception as e:
        all_data[code] = []

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(all_data, f, ensure_ascii=False)
