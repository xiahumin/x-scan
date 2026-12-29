#!/usr/bin/env python3
# X扫榜脚本：FxTwitter公开接口，零token
# 时间线接口优先，失败时退到账号资料接口；日期按北京时间。
import datetime
import json
import os
import time
import urllib.request

ACCOUNTS = ["OpenAI", "AnthropicAI", "GoogleDeepMind", "SpaceXAI", "deepseek_ai"]
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
BEIJING = datetime.timezone(datetime.timedelta(hours=8))


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def fetch_retry(url, tries=2):
    last = None
    for i in range(tries):
        try:
            return fetch(url)
        except Exception as e:  # noqa: BLE001 - 记录后重试/兜底
            last = e
            if i + 1 < tries:
                time.sleep(4 * (i + 1))
    raise last


FALLBACK = {"SpaceXAI": "xai"}  # 新号接口暂404时退旧号，资料里写明已迁新号


def scan_account(a):
    item = {"account": a, "posts": [], "profile": None, "errors": []}
    return _scan(a, item)


def _scan(a, item):
    try:
        d = fetch_retry(f"https://api.fxtwitter.com/2/profile/{a}/statuses?count=20")
        for s in d.get("results") or []:
            item["posts"].append({
                "id": s.get("id"), "url": s.get("url"), "text": s.get("text"),
                "created_at": s.get("created_at"), "likes": s.get("likes"),
                "reposts": s.get("reposts"), "replies": s.get("replies"),
                "views": s.get("views"),
            })
    except Exception as e:  # noqa: BLE001
        item["errors"].append(f"statuses: {e}")
    try:
        d = fetch_retry(f"https://api.fxtwitter.com/{a}")
        u = d.get("user") or {}
        item["profile"] = {k: u.get(k) for k in
                           ("screen_name", "name", "followers", "following",
                            "tweets", "media_count", "description")}
    except Exception as e:  # noqa: BLE001
        item["errors"].append(f"profile: {e}")
    return item


def main():
    now = datetime.datetime.now(BEIJING)
    # 接口时好时坏：最多三轮，逐账号保留帖子最多的一轮结果
    best = {}
    for _round in range(3):
        for a in ACCOUNTS:
            if best.get(a, {}).get("posts"):
                continue
            item = scan_account(a)
            if not item["posts"] and not item["profile"] and a in FALLBACK:
                fb = scan_account(FALLBACK[a])
                fb["account"] = a
                fb["fallback_from"] = FALLBACK[a]
                fb["errors"] = item["errors"] + fb["errors"]
                item = fb
            prev = best.get(a)
            if prev is None or len(item["posts"]) > len(prev["posts"]):
                if prev and prev.get("profile") and not item.get("profile"):
                    item["profile"] = prev["profile"]
                best[a] = item
        if all(best[a]["posts"] for a in ACCOUNTS if a not in FALLBACK):
            break
    items = [best[a] for a in ACCOUNTS]
    out = {
        "date": now.isoformat(),
        "accounts_ok": sum(1 for i in items if i["posts"] or i["profile"]),
        "posts_total": sum(len(i["posts"]) for i in items),
        "items": items,
    }
    os.makedirs("data", exist_ok=True)
    fn = f"data/scan-{now.date()}.json"
    with open(fn, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("saved", fn, "accounts_ok", out["accounts_ok"], "posts", out["posts_total"])


if __name__ == "__main__":
    main()
