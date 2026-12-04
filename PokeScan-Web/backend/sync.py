#!/usr/bin/env python3
"""Nightly catalog builder: English (Pokemon TCG API) + Japanese (TCGdex) -> out/cards.json

English prices are the TCGplayer prices the Pokemon TCG API republishes (market = recent sales,
low = cheapest listing). Japanese cards get prices only if JA_PRICES=1 AND TCGdex has them.
Never overwrites the previous output if a source fails or looks truncated.
"""
import json, os, sys, time, datetime as dt
from concurrent.futures import ThreadPoolExecutor
import requests

PTCG = "https://api.pokemontcg.io/v2"
TCGDEX = "https://api.tcgdex.net/v2"
MIN_EN = int(os.environ.get("MIN_EN", 15000))
MIN_JA = int(os.environ.get("MIN_JA", 1000))


def get(url, params=None, headers=None, tries=6):
    for i in range(tries):
        try:
            r = requests.get(url, params=params, headers=headers, timeout=60)
            if r.status_code == 200:
                return r.json()
            if r.status_code in (429, 500, 502, 503, 504):
                time.sleep(2 ** i)
                continue
            r.raise_for_status()
        except requests.RequestException:
            if i == tries - 1:
                raise
            time.sleep(2 ** i)
    raise RuntimeError(f"giving up on {url}")


def english_cards():
    key = os.environ.get("POKEMONTCG_API_KEY")
    headers = {"X-Api-Key": key} if key else {}
    out, page = [], 1
    while True:
        data = get(f"{PTCG}/cards", {"page": page, "pageSize": 250,
                   "select": "id,name,number,set,images,tcgplayer"}, headers)
        for c in data["data"]:
            tp = c.get("tcgplayer") or {}
            prices = {v: {"market": p.get("market"), "low": p.get("low")}
                      for v, p in (tp.get("prices") or {}).items()}
            s = c.get("set") or {}
            out.append({
                "id": c["id"], "lang": "en", "name": c["name"], "number": c.get("number", ""),
                "setId": s.get("id", ""), "setName": s.get("name", ""),
                "setTotal": s.get("printedTotal"),
                "image": (c.get("images") or {}).get("small"),
                "url": tp.get("url"), "prices": prices,
            })
        print(f"en page {page}: {len(out)} cards", flush=True)
        if not data["data"] or page * 250 >= data.get("totalCount", 0):
            break
        page += 1
    return out


def ja_price(card_id):
    try:
        d = get(f"{TCGDEX}/ja/cards/{card_id}")
    except Exception:
        return {}
    tp = (d.get("pricing") or {}).get("tcgplayer") or {}
    prices = {}
    for k, v in tp.items():
        if isinstance(v, dict) and (v.get("marketPrice") is not None or v.get("lowPrice") is not None):
            prices[k] = {"market": v.get("marketPrice"), "low": v.get("lowPrice")}
    return prices


def japanese_cards():
    out = []
    for s in get(f"{TCGDEX}/ja/sets"):
        d = get(f"{TCGDEX}/ja/sets/{s['id']}")
        total = (d.get("cardCount") or {}).get("official") or (s.get("cardCount") or {}).get("official")
        for c in d.get("cards", []):
            img = c.get("image")
            out.append({
                "id": f"ja-{c['id']}", "lang": "ja", "name": c.get("name", ""),
                "number": c.get("localId", ""), "setId": s["id"], "setName": d.get("name", s.get("name", "")),
                "setTotal": total, "image": f"{img}/low.webp" if img else None,
                "url": None, "prices": {},
            })
        print(f"ja set {s['id']}: {len(out)} cards", flush=True)
    if os.environ.get("JA_PRICES") == "1":
        with ThreadPoolExecutor(8) as ex:
            for c, p in zip(out, ex.map(lambda c: ja_price(c["id"][3:]), out)):
                c["prices"] = p
    return out


def main():
    en, ja = english_cards(), japanese_cards()
    if len(en) < MIN_EN or len(ja) < MIN_JA:
        sys.exit(f"refusing to publish: en={len(en)} (min {MIN_EN}), ja={len(ja)} (min {MIN_JA})")
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    os.makedirs("out", exist_ok=True)
    with open("out/cards.json.tmp", "w", encoding="utf-8") as f:
        json.dump({"generated": now, "cards": en + ja}, f, ensure_ascii=False, separators=(",", ":"))
    os.replace("out/cards.json.tmp", "out/cards.json")
    with open("out/meta.json", "w") as f:
        json.dump({"generated": now, "en": len(en), "ja": len(ja)}, f)
    print(f"done: {len(en)} en, {len(ja)} ja")


if __name__ == "__main__":
    main()
