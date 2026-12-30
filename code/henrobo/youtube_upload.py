"""その日の動画を YouTube に上げ、タイトル・説明・サムネイルを付ける。#106 の youtube_upload.py を流用。

YouTube Data API(プログラムから YouTube を操作する窓口)を使う。chrome-devtools の Chrome では
Google にログインできなかったため、cutout-chronicles と同じ許可のしるしを使う(同じチャンネル)。
許可のしるしは ~/.config/cutout-chronicles/youtube/token.json。リポジトリには入れない。

カテゴリは 28(科学と技術)。youtube.md に「## カテゴリ」の節があれば、その先頭の番号を使う(音楽理論の連載は 27 教育。#214)。言語 ja、子ども向けではない。
公開は記事と同時に人が決めるので、ここでは非公開(private)で上げる。

使い方:
  uv run --with google-auth --with google-api-python-client python code/henrobo/youtube_upload.py <その日のフォルダ>
  uv run ... youtube_upload.py <その日のフォルダ> --check           投稿先のチャンネルと文面を表示する。何も送らない
  uv run ... youtube_upload.py <その日のフォルダ> --update <動画ID>  タイトルと説明だけ送り直す(記事の URL を入れたあとなど)
動画は ~/henrobo-video/<Issue番号>/henrobo-<Issue番号>.mp4。Issue番号は log.md の issue から読む。
文面は youtube.md から読む。記事の URL がまだ「(URL)」のときは、その行を外す。
"""
import os
import re
import sys
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

if len(sys.argv) < 2 or not (Path(sys.argv[1]) / "log.md").is_file():
    sys.exit("使い方: youtube_upload.py <その日のフォルダ> [--check | --update <動画ID>]")
DAY = Path(sys.argv[1]).resolve()
ISSUE = re.search(r"^issue:\s*(\d+)", (DAY / "log.md").read_text(encoding="utf-8"), re.M).group(1)
VIDEO = Path.home() / f"henrobo-video/{ISSUE}/henrobo-{ISSUE}.mp4"
THUMB = DAY / "assets/thumbnail.jpg"
TOKEN = Path.home() / ".config/cutout-chronicles/youtube/token.json"


def texts():
    s = (DAY / "youtube.md").read_text(encoding="utf-8")
    sec = lambda name: s.split(f"## {name}\n", 1)[1].split("\n## ", 1)[0].strip()
    title = sec("タイトル")
    desc = "\n".join(l for l in sec("説明").splitlines() if "(URL)" not in l)
    desc = re.sub(r"\n{3,}", "\n\n", desc)
    tags = [t.strip() for t in sec("タグ").split(",") if t.strip()]
    cat = re.match(r"\d+", sec("カテゴリ")).group() if "## カテゴリ\n" in s else "28"
    return title, desc, tags, cat


def youtube():
    c = Credentials.from_authorized_user_file(str(TOKEN))
    if not c.valid:
        c.refresh(Request())
    return build("youtube", "v3", credentials=c)


def main():
    title, desc, tags, cat = texts()
    yt = youtube()
    snippet = {"title": title, "description": desc, "tags": tags, "categoryId": cat,
               "defaultLanguage": "ja", "defaultAudioLanguage": "ja"}
    args = sys.argv[2:]
    if args == ["--check"]:
        ch = yt.channels().list(part="snippet", mine=True).execute()["items"][0]
        print("チャンネル:", ch["snippet"]["title"], ch["id"])
        print("動画:", VIDEO, f"{VIDEO.stat().st_size / 1e6:.0f}MB", "サムネイル:", THUMB.is_file())
        print("タイトル:", title, f"{len(title)}字", "説明:", f"{len(desc)}字", "タグ:", tags, "カテゴリ:", cat)
        return
    if len(args) == 2 and args[0] == "--update":
        vid = args[1]
        yt.videos().update(part="snippet", body={"id": vid, "snippet": snippet}).execute()
        print("updated", vid)
        return
    if args:
        sys.exit(f"分からない引数です: {args}")
    body = {"snippet": snippet, "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False}}
    req = yt.videos().insert(part="snippet,status", body=body,
                             media_body=MediaFileUpload(str(VIDEO), chunksize=16 * 1024 * 1024, resumable=True))
    res = None
    while res is None:
        status, res = req.next_chunk()
        if status:
            print(f"送信中 {status.progress() * 100:.0f}%", flush=True)
    vid = res["id"]
    print("uploaded", vid, f"https://youtu.be/{vid}")
    yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(THUMB), mimetype="image/jpeg")).execute()
    print("thumbnail set")


if __name__ == "__main__":
    main()
