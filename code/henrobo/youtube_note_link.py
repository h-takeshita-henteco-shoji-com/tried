"""公開済みの YouTube 動画の説明文に、note の記事の URL を1行足す。

noteの記事は動画の後に公開するので、URL は後から足すことになる。
今の説明文を YouTube から読み、「コードと記録:」の行の前に「記事(note): <URL>」を入れる。
videos.update は、送らなかった項目を消すことがあるので、タイトル・タグ・カテゴリ・言語は、読んだ値をそのまま送り返す。

使い方:
  uv run --with google-auth --with google-api-python-client python code/henrobo/youtube_note_link.py <動画ID> <noteのURL> [--write]
--write を付けなければ、足した後の説明文を表示するだけで、YouTube は変えない。
認証ファイルは youtube_upload.py と同じ(~/.config/cutout-chronicles/youtube/token.json。リポジトリには入れない)。
"""
import sys
import time
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

TOKEN = Path.home() / ".config/cutout-chronicles/youtube/token.json"
KEEP = ("title", "tags", "categoryId", "defaultLanguage", "defaultAudioLanguage")
MARK = "コードと記録:"


def youtube():
    c = Credentials.from_authorized_user_file(str(TOKEN))
    if not c.valid:
        c.refresh(Request())
    return build("youtube", "v3", credentials=c)


def read(yt, vid):
    items = yt.videos().list(part="snippet", id=vid).execute()["items"]
    if not items:
        sys.exit(f"動画が見つからない: {vid}")
    return items[0]["snippet"]


def main():
    write = "--write" in sys.argv
    vid, url = [a for a in sys.argv[1:] if a != "--write"]
    if not url.startswith("https://note.com/"):
        sys.exit(f"note の URL ではない: {url}")
    yt = youtube()
    old = read(yt, vid)
    if url in old["description"]:
        print("もう入っている", vid)
        return
    lines = old["description"].split("\n")
    at = [i for i, l in enumerate(lines) if l.startswith(MARK)]
    if len(at) != 1:
        sys.exit(f"「{MARK}」の行が1つではない({len(at)}行)。手で直す")
    lines.insert(at[0], f"記事(note): {url}")
    new = "\n".join(lines)
    print(old["title"], "\n----\n" + new + "\n----")
    if not write:
        print("表示だけ。書き込むには --write を付ける")
        return
    snippet = {k: old[k] for k in KEEP if k in old} | {"description": new}
    yt.videos().update(part="snippet", body={"id": vid, "snippet": snippet}).execute()
    for _ in range(6):  # 書いた直後は、古い説明文が返ることがある(#213)
        time.sleep(3)
        got = read(yt, vid)
        if got["description"] == new:
            break
    bad = [k for k in KEEP if got.get(k) != old.get(k)]
    print("書き込んだ", vid, "説明文の一致:", got["description"] == new, "ほかに変わった項目:", bad or "なし")


if __name__ == "__main__":
    main()
