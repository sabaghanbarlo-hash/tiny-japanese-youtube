#!/usr/bin/env python3
"""Upload a rendered lesson to YouTube using your own Google OAuth app.

Usage: python upload.py output/<lesson>.mp4
Reads <lesson>.description.txt (first line = title) and <lesson>.thumbnail.png next to the video.
Needs these environment variables (GitHub Actions secrets):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
Optional:
  YT_PRIVACY   private (default) | unlisted | public
  YT_CATEGORY  YouTube category id (default 27 = Education)
  FORCE_UPLOAD 1 = upload even if this lesson was already uploaded
  PUBLISH_AT   UTC time (YYYY-MM-DDTHH:MM:SSZ): upload as private and let YouTube publish it then
"""
import json, os, re, sys, time
import requests

TOKEN_URL = os.environ.get("YT_TOKEN_URL", "https://oauth2.googleapis.com/token")
UPLOAD_API = os.environ.get("YT_UPLOAD_API", "https://www.googleapis.com/upload/youtube/v3")
CHUNK = 8 * 1024 * 1024            # must be a multiple of 256 KiB
TAGS = ["learn japanese", "japanese lesson", "japanese story", "JLPT", "beginner japanese", "tiny japanese"]


# ---------------------------------------------------------------- search optimizer (added)
# Turns the generic generated title / description / tags into search-optimized ones.
# Every upload (stories, lessons, Shorts, cross-posted Reels) goes through enhance(). If anything goes wrong
# it returns the original values, so an upload is never blocked by it.
LANG_NAME = "Japanese"
CHANNEL_NAME = "Tiny Japanese"
SUB_URL = "https://www.youtube.com/@tinyjapanese?sub_confirmation=1"
OTHER_LINE = "\U0001F1EB\U0001F1F7 Also learning French? Check out Tiny French: https://www.youtube.com/@tinyfrench9"
OLD_STORY = " | Learn Japanese with a story, vocabulary, grammar & quiz"
OLD_SHORT = " | Learn Japanese in 1 minute"
BASE_TAGS = ['learn Japanese', 'Japanese for beginners', 'JLPT N5', 'beginner Japanese', 'Japanese lessons', 'Japanese phrases for beginners', 'Tiny Japanese', 'learn Japanese for beginners', 'Japanese vocabulary', 'JLPT N5 vocabulary', 'Japanese language']
SHORT_TAGS = ['Japanese shorts', 'learn Japanese shorts', 'Japanese in 1 minute', 'Japanese phrases for travel', 'shorts']
STORY_TAGS = ['Japanese story', 'learn Japanese with stories', 'Japanese listening practice', 'Mika and Alex', 'Japanese subtitles']
STORY_SUFFIXES = [' | Japanese for Beginners (JLPT N5 Story, Vocab & Quiz)', ' | JLPT N5 Story, Vocab & Quiz', ' | JLPT N5 Story & Quiz']
SHORT_HASHTAGS = "#LearnJapanese #JapaneseForBeginners #Shorts #JLPTN5 #Nihongo"
STORY_HASHTAGS = "#LearnJapanese #JLPTN5 #JapaneseForBeginners #JapaneseStory #Nihongo"
SEO_SHORT = "Japanese for beginners (JLPT N5) in under a minute."
GENERIC_SHORT_INTRO = "A tiny Japanese story and a quick quiz with Mika and Alex. Follow for a new lesson every day!"
VOCAB_MODE = "romaji"
_DROP_LINE = re.compile(r"^(Follow @|Also learning (French|Japanese)\?|Send this to a friend|Subscribe for a new phrase)", re.I)


def _fit_tags(items, limit=470):
    """Keep tags unique and under YouTube's 500-character limit (spaces count double)."""
    out, used, seen = [], 0, set()
    for x in items:
        x = re.sub(r"[<>]", "", str(x)).strip()
        if not x or x.lower() in seen:
            continue
        cost = len(x) + (2 if " " in x else 0) + 1
        if used + cost > limit:
            continue
        seen.add(x.lower()); out.append(x); used += cost
    return out


def _vocab_tags(description):
    tags = []
    for line in description.splitlines():
        m = re.match(r"^(.{1,40}?) \(([^()]{1,40})\) - (.{1,40})$", line.strip())
        if not m:
            continue
        word, reading, meaning = m.groups()
        tags.append(reading if VOCAB_MODE == "romaji" else word)
        if re.fullmatch(r"[A-Za-z' ]{2,24}", meaning) and not meaning.lower().startswith("to ") and len(meaning.split()) <= 3:
            tags.append(f"{meaning} in {LANG_NAME}")
        if len(tags) >= 8:
            break
    return tags


def enhance(title, description, is_short=None):
    """Return (title, description, tags). Safe to call twice; never raises."""
    try:
        t, d = title.strip(), description.strip()
        done = "sub_confirmation" in d
        is_story = OLD_STORY.lower() in t.lower() or "\nchapters\n" in ("\n" + d.lower() + "\n")
        if is_short is None:
            is_short = (not is_story) and ("#shorts" in (t + "\n" + d).lower() or OLD_SHORT.lower() in t.lower())
        if not done:
            t = re.sub(r"\s*#shorts\s*$", "", t, flags=re.I).strip()
            if is_story:
                base = re.sub(re.escape(OLD_STORY), "", t, flags=re.I).strip()
                for suf in STORY_SUFFIXES:
                    if len(base + suf) <= 100:
                        t = base + suf
                        break
            elif LANG_NAME.lower() not in t.lower() and len(t + " | Learn " + LANG_NAME) <= 100:
                t = t + " | Learn " + LANG_NAME
            base = t.split(" | ")[0].strip()
            lines = [l for l in d.splitlines() if not _DROP_LINE.match(l.strip())]
            while lines and (not lines[-1].strip() or re.fullmatch(r"(#\w+\s*)+", lines[-1].strip())):
                lines.pop()
            if is_short and lines and lines[0].strip() == GENERIC_SHORT_INTRO:
                lines[0] = f"{base} \U0001F338 {SEO_SHORT}"
            elif is_short and "for beginners" not in " ".join(lines).lower():
                lines[1:1] = ["", SEO_SHORT]
            q = (f"Which {LANG_NAME} phrase should we teach next? Tell us in the comments! \U0001F447" if is_short
                 else "What was your favorite new word from this story? Tell us in the comments! \U0001F4AC")
            footer = [f"\U0001F4AC {q}", f"\U0001F449 Send this to a friend who is learning {LANG_NAME}.",
                      f"\U0001F514 Subscribe to {CHANNEL_NAME}: {SUB_URL}", OTHER_LINE, "",
                      SHORT_HASHTAGS if is_short else STORY_HASHTAGS]
            d2 = "\n".join(lines).rstrip() + "\n\n" + "\n".join(footer)
            if len(d2.encode("utf-8")) <= 4900:
                d = d2
            else:
                print("::warning::description too long for the footer; left as is", file=sys.stderr)
        base = t.split(" | ")[0].strip()
        tags = _fit_tags(_vocab_tags(d) + ([base.lower()] if 3 < len(base) <= 60 and re.fullmatch(r"[\w' ,&-]+", base) else []) + BASE_TAGS
                         + (SHORT_TAGS if is_short else STORY_TAGS))
        return t, d, tags
    except Exception as e:   # never block an upload
        print(f"::warning::metadata optimizer skipped: {e}", file=sys.stderr)
        return title, description, list(TAGS)


def fail(msg):
    print(f"::error::{msg}", file=sys.stderr)
    sys.exit(1)


def clean(text, limit):
    text = re.sub(r"[<>]", "", text).strip()
    if len(text) <= limit:
        return text
    cut = text[:limit - 1].rsplit(" ", 1)[0] or text[:limit - 1]
    return cut.rstrip(" |,-") + "…"


def access_token():
    for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"):
        if not os.environ.get(k):
            fail(f"{k} is not set. Add it under repo Settings > Secrets and variables > Actions.")
    r = requests.post(TOKEN_URL, data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=60)
    if r.status_code != 200:
        hint = ""
        if "invalid_grant" in r.text:
            hint = (" The login was cancelled or expired. Check that the app is 'In production' (not Testing), "
                    "then repeat the OAuth Playground step to get a new refresh token.")
        fail(f"Google refused the login ({r.status_code}): {r.text[:300]}.{hint}")
    return r.json()["access_token"]


def upload_video(token, path, snippet, status):
    size = os.path.getsize(path)
    meta = {"snippet": snippet, "status": status}
    r = requests.post(f"{UPLOAD_API}/videos?uploadType=resumable&part=snippet,status",
                      headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8",
                               "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)},
                      data=json.dumps(meta), timeout=60)
    if r.status_code != 200:
        if "quotaExceeded" in r.text or "uploadLimitExceeded" in r.text:
            fail("YouTube says the daily upload limit has been reached. Try again tomorrow.")
        fail(f"Could not start the upload ({r.status_code}): {r.text[:400]}")
    session = r.headers["Location"]
    sent, tries = 0, 0
    with open(path, "rb") as f:
        while True:
            f.seek(sent)
            chunk = f.read(CHUNK)
            end = sent + len(chunk) - 1
            try:
                r = requests.put(session, data=chunk, timeout=300, headers={
                    "Content-Length": str(len(chunk)), "Content-Type": "video/mp4",
                    "Content-Range": f"bytes {sent}-{end}/{size}"})
            except requests.RequestException as e:
                r = None
                print(f"upload chunk error: {e}", file=sys.stderr)
            if r is not None and r.status_code in (200, 201):
                return r.json()["id"]
            if r is not None and r.status_code == 308:
                rng = r.headers.get("Range")
                sent = int(rng.split("-")[1]) + 1 if rng else 0
                tries = 0
                continue
            tries += 1
            if tries > 6 or (r is not None and r.status_code in (400, 401, 403, 404)):
                fail(f"Upload failed ({r.status_code if r is not None else 'no response'}): {(r.text[:400] if r is not None else '')}")
            time.sleep(5 * tries)
            try:   # ask YouTube how much it already has, then continue from there
                q = requests.put(session, headers={"Content-Length": "0", "Content-Range": f"bytes */{size}"}, timeout=60)
                if q.status_code in (200, 201):
                    return q.json()["id"]
                rng = q.headers.get("Range")
                sent = int(rng.split("-")[1]) + 1 if rng else 0
            except requests.RequestException:
                pass


def set_thumbnail(token, video_id, path):
    if not os.path.exists(path):
        return "no thumbnail file"
    with open(path, "rb") as f:
        r = requests.post(f"{UPLOAD_API}/thumbnails/set?videoId={video_id}&uploadType=media", data=f.read(), timeout=120,
                          headers={"Authorization": f"Bearer {token}", "Content-Type": "image/jpeg" if path.endswith(".jpg") else "image/png"})
    if r.status_code == 200:
        return "set"
    return f"not set ({r.status_code}): the channel may need phone verification for custom thumbnails"


def main():
    if len(sys.argv) != 2 or not sys.argv[1].endswith(".mp4"):
        fail("usage: python upload.py output/<lesson>.mp4")
    video = sys.argv[1]
    folder, stem = os.path.dirname(video) or ".", os.path.basename(video)[:-4]
    marker = os.path.join("docs", "videos", stem + ".youtube.txt")
    if os.path.exists(marker) and os.environ.get("FORCE_UPLOAD") != "1":
        print(f"{stem} was already uploaded ({marker}); skipping. Set FORCE_UPLOAD=1 to upload again.")
        return
    desc_path = os.path.join(folder, stem + ".description.txt")
    lines = open(desc_path, encoding="utf-8").read().splitlines() if os.path.exists(desc_path) else [stem]
    title = clean(lines[0], 100) or stem
    description = clean("\n".join(lines[1:]), 4900)
    title, description, tags = enhance(title, description)
    title = clean(title, 100) or stem
    description = clean(description, 4900)
    privacy = (os.environ.get("YT_PRIVACY") or "private").strip().lower()
    if privacy not in ("private", "unlisted", "public"):
        fail(f"YT_PRIVACY must be private, unlisted or public (got '{privacy}')")
    token = access_token()
    snippet = {"title": title, "description": description, "tags": tags,
               "categoryId": os.environ.get("YT_CATEGORY") or "27",
               "defaultLanguage": "en", "defaultAudioLanguage": "en"}
    status = {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}
    publish_at = (os.environ.get("PUBLISH_AT") or "").strip()
    if publish_at:
        status = {"privacyStatus": "private", "publishAt": publish_at, "selfDeclaredMadeForKids": False}
    print(f"Uploading '{title}' as {status['privacyStatus']}" + (f" (goes public {publish_at})" if publish_at else "") + f" ({os.path.getsize(video) / 1e6:.1f} MB)…")
    vid = upload_video(token, video, snippet, status)
    thumb = set_thumbnail(token, vid, os.path.join(folder, stem + ".thumbnail.png"))
    url = f"https://youtu.be/{vid}"
    open(os.path.join(folder, stem + ".youtube.txt"), "w", encoding="utf-8").write(f"{url}\nprivacy: {status['privacyStatus']}\n" + (f"publishAt: {publish_at}\n" if publish_at else "") + f"thumbnail: {thumb}\n")
    print(f"Uploaded: {url} (thumbnail {thumb})")


if __name__ == "__main__":
    main()
