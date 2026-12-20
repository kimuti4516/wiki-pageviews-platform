"""日本語版 Wikipedia の日別閲覧数トップ1000を取得し、S3 に JSON で保存する。"""
import datetime
import json
import os
import urllib.request

import boto3

PROJECT = os.environ.get("WIKI_PROJECT", "ja.wikipedia")
BUCKET = os.environ["DATA_BUCKET"]
USER_AGENT = os.environ.get(
    "USER_AGENT",
    "wiki-pageviews-platform/0.1 (https://github.com/kimuti4516/wiki-pageviews-platform)",
)

s3 = boto3.client("s3")


def fetch_top(day: datetime.date) -> dict:
    url = (
        "https://wikimedia.org/api/rest_v1/metrics/pageviews/top/"
        f"{PROJECT}/all-access/{day:%Y/%m/%d}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)


def handler(event, context):
    # event に {"date": "2026-12-01"} があればその日、なければ2日前（UTC）を取得
    if event and event.get("date"):
        day = datetime.date.fromisoformat(event["date"])
    else:
        day = datetime.datetime.now(datetime.timezone.utc).date() - datetime.timedelta(days=2)

    data = fetch_top(day)
    key = f"raw/top_pageviews/dt={day:%Y-%m-%d}/{PROJECT}.json"
    s3.put_object(
        Bucket=BUCKET,
        Key=key,
        Body=json.dumps(data, ensure_ascii=False).encode("utf-8"),
        ContentType="application/json",
    )
    articles = data["items"][0]["articles"]
    return {"key": key, "articles": len(articles), "top1": articles[0]["article"]}


if __name__ == "__main__":
    print(handler({}, None))
