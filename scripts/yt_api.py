"""YouTube Data API helper for the owner's channel (runs in GitHub Actions with
the YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN secrets; never prints them).

    python scripts/yt_api.py fetch       # new comments -> youtube/comments/inbox.json
    python scripts/yt_api.py reply       # youtube/comments/outbox.json -> posted replies, logged
    python scripts/yt_api.py stats       # views/likes/comments of the latest 50 uploads -> youtube/comments/stats.json (+ history)
    python scripts/yt_api.py playlists   # make sure «Shorts فارسی» / «English Shorts» exist, file our Shorts into them

Quota (10,000 units/day free): list = 1 unit, reply / playlist insert = 50 units.
"""
import datetime as dt
import json
import os
import pathlib
import re
import sys
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
C = ROOT / "youtube" / "comments"
API = "https://www.googleapis.com/youtube/v3/"
PLAYLISTS = {"fa": "Shorts فارسی", "en": "English Shorts"}
MAX_AGE_DAYS = 60


def token():
    body = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
                                   "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    with urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=body), timeout=30) as r:
        return json.load(r)["access_token"]


TOK = None


def call(method, path, params=None, body=None):
    global TOK
    TOK = TOK or token()
    url = API + path + ("?" + urllib.parse.urlencode(params, doseq=True) if params else "")
    req = urllib.request.Request(url, method=method, headers={"Authorization": f"Bearer {TOK}", "Content-Type": "application/json"},
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise SystemExit(f"API {method} {path} -> {e.code}: {e.read().decode()[:400]}")


def load(p, default):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return default


def save(p, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def my_channel():
    ch = call("GET", "channels", {"part": "id,snippet,contentDetails", "mine": "true"})["items"][0]
    return ch["id"], ch["snippet"]["title"], ch["contentDetails"]["relatedPlaylists"]["uploads"]


def fetch():
    cid, title, _ = my_channel()
    log = load(C / "log.json", [])
    done = {r["commentId"] for r in log}
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=MAX_AGE_DAYS)
    items, page, titles = [], None, {}
    for _ in range(5):
        p = {"part": "snippet,replies", "allThreadsRelatedToChannelId": cid, "order": "time", "maxResults": 100, "textFormat": "plainText"}
        if page:
            p["pageToken"] = page
        res = call("GET", "commentThreads", p)
        for t in res.get("items", []):
            top = t["snippet"]["topLevelComment"]
            s = top["snippet"]
            when = dt.datetime.fromisoformat(s["publishedAt"].replace("Z", "+00:00"))
            if when < cutoff:
                page = None
                break
            replies = t.get("replies", {}).get("comments", [])
            owner_replied = any(r["snippet"].get("authorChannelId", {}).get("value") == cid for r in replies)
            if s.get("authorChannelId", {}).get("value") == cid or owner_replied or top["id"] in done:
                continue
            items.append({"commentId": top["id"], "videoId": t["snippet"].get("videoId"), "author": s.get("authorDisplayName"),
                          "text": s.get("textDisplay", "")[:2000], "likes": s.get("likeCount", 0), "publishedAt": s["publishedAt"],
                          "otherReplies": [r["snippet"].get("textDisplay", "")[:300] for r in replies[:3]]})
        else:
            page = res.get("nextPageToken")
        if not page:
            break
    vids = sorted({i["videoId"] for i in items if i["videoId"]})
    for k in range(0, len(vids), 50):
        for v in call("GET", "videos", {"part": "snippet", "id": ",".join(vids[k:k + 50])}).get("items", []):
            titles[v["id"]] = v["snippet"]["title"]
    for i in items:
        i["videoTitle"] = titles.get(i["videoId"], "")
    save(C / "inbox.json", {"channel": title, "fetched_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "comments": items})
    print(f"channel ok; {len(items)} unanswered comments from the last {MAX_AGE_DAYS} days")


def reply():
    out = load(C / "outbox.json", [])
    log = load(C / "log.json", [])
    done = {r["commentId"] for r in log}
    posted = 0
    for r in out:
        if r["commentId"] in done or not r.get("text", "").strip():
            continue
        res = call("POST", "comments", {"part": "snippet"}, {"snippet": {"parentId": r["commentId"], "textOriginal": r["text"].strip()}})
        log.append({"commentId": r["commentId"], "replyId": res.get("id"), "text": r["text"].strip(), "postedAt": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
        posted += 1
    save(C / "log.json", log)
    save(C / "outbox.json", [])
    print(f"posted {posted} replies")


def playlists():
    cid, _, uploads = my_channel()
    have, page = {}, None
    while True:
        p = {"part": "snippet", "mine": "true", "maxResults": 50}
        if page:
            p["pageToken"] = page
        res = call("GET", "playlists", p)
        for pl in res.get("items", []):
            have[pl["snippet"]["title"]] = pl["id"]
        page = res.get("nextPageToken")
        if not page:
            break
    for lang, name in PLAYLISTS.items():
        if name not in have:
            res = call("POST", "playlists", {"part": "snippet,status"}, {"snippet": {"title": name, "description": "Shorts آموزش سلامت دهان و دندان" if lang == "fa" else "Oral health and dental education Shorts", "defaultLanguage": lang}, "status": {"privacyStatus": "public"}})
            have[name] = res["id"]
            print("created playlist", name)
    # our Shorts: folders with post.md (title, lang)
    ours = {}
    for d in sorted((ROOT / "youtube").glob("20*-*")):
        md = (d / "post.md").read_text(encoding="utf-8") if (d / "post.md").exists() else ""
        t = re.search(r"^title:\s*(.+)$", md, re.M)
        lg = re.search(r"^lang:\s*(\w+)", md, re.M)
        if t:
            ours[re.sub(r"\s*#Shorts\s*$", "", t.group(1)).strip()[:40]] = lg.group(1) if lg else "fa"
    uploaded, page = [], None
    for _ in range(4):
        p = {"part": "snippet", "playlistId": uploads, "maxResults": 50}
        if page:
            p["pageToken"] = page
        res = call("GET", "playlistItems", p)
        uploaded += [(i["snippet"]["resourceId"]["videoId"], i["snippet"]["title"]) for i in res.get("items", [])]
        page = res.get("nextPageToken")
        if not page:
            break
    members = {}
    for name, pid in have.items():
        if name in PLAYLISTS.values():
            res = call("GET", "playlistItems", {"part": "snippet", "playlistId": pid, "maxResults": 50})
            members[name] = {i["snippet"]["resourceId"]["videoId"] for i in res.get("items", [])}
    added = 0
    for vid, title in uploaded:
        for key, lang in ours.items():
            if title.startswith(key[:25]):
                name = PLAYLISTS.get(lang, PLAYLISTS["fa"])
                if vid not in members.get(name, set()):
                    call("POST", "playlistItems", {"part": "snippet"}, {"snippet": {"playlistId": have[name], "resourceId": {"kind": "youtube#video", "videoId": vid}}})
                    added += 1
                    print("added", vid, "to", name)
    save(C / "playlists.json", {k: v for k, v in have.items() if k in PLAYLISTS.values()})
    print(f"playlists ok; added {added}")


def stats():
    """Exact public counters for the last 50 uploads (2 units). Appends a dated
    snapshot to stats-history.json so later runs can read views at fixed ages."""
    _, _, uploads = my_channel()
    res = call("GET", "playlistItems", {"part": "contentDetails", "playlistId": uploads, "maxResults": 50})
    ids = [i["contentDetails"]["videoId"] for i in res.get("items", [])]
    now = dt.datetime.now(dt.timezone.utc)
    rows = []
    for k in range(0, len(ids), 50):
        for v in call("GET", "videos", {"part": "snippet,statistics,contentDetails", "id": ",".join(ids[k:k + 50])}).get("items", []):
            pub = dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
            st = v.get("statistics", {})
            rows.append({"id": v["id"], "title": v["snippet"]["title"], "publishedAt": v["snippet"]["publishedAt"],
                         "age_h": round((now - pub).total_seconds() / 3600, 1), "duration": v["contentDetails"].get("duration"),
                         "views": int(st.get("viewCount", 0)), "likes": int(st.get("likeCount", 0)), "comments": int(st.get("commentCount", 0))})
    save(C / "stats.json", {"fetched_at": now.isoformat(timespec="seconds"), "videos": rows})
    hist = load(C / "stats-history.json", [])
    hist.append({"at": now.isoformat(timespec="seconds"), "v": {r["id"]: [r["age_h"], r["views"], r["likes"], r["comments"]] for r in rows}})
    save(C / "stats-history.json", hist[-400:])
    print(f"stats ok; {len(rows)} videos")


if __name__ == "__main__":
    {"fetch": fetch, "reply": reply, "playlists": playlists, "stats": stats}[sys.argv[1]]()
