#!/usr/bin/env python3
"""Hämtar 20-F och 6-K (utländsk emittent) som text: python3 fpi_fetch.py TICKER UTMAPP [--years 10] [--sixk 30]
20-F: huvuddokumentet -> UTMAPP/20f/20-F_<datum>.txt
6-K: alla htm-bilagor (pressmeddelanden ligger i ex99) -> UTMAPP/6k/<datum>_<fil>.txt
Skriver manifest_fpi.json med form, datum, URL. User-Agent som edgar_fetch.py."""
import json, os, re, sys, time, urllib.request, html
UA = os.environ.get("SEC_USER_AGENT") or open(os.path.expanduser("~/.config/casereport/sec_user_agent")).read().strip()
def get(url):
    for i in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60).read()
        except Exception as e:
            if i == 2: raise
            time.sleep(2)
def text(b):
    t = b.decode("utf-8", "ignore")
    t = re.sub(r"(?is)<(script|style|ix:header).*?</\1>", " ", t)
    t = re.sub(r"(?i)<br\s*/?>|</(p|div|tr|li|h\d)>", "\n", t)
    t = re.sub(r"(?i)</t[dh]>", " | ", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"[ \t\xa0]+", " ", re.sub(r"\n\s*\n+", "\n", t))
def main():
    a = sys.argv[1:]; tick, out = a[0].upper(), a[1]
    years = int(a[a.index("--years") + 1]) if "--years" in a else 10
    nsix = int(a[a.index("--sixk") + 1]) if "--sixk" in a else 30
    tk = json.loads(get("https://www.sec.gov/files/company_tickers.json"))
    cik = next(int(v["cik_str"]) for v in tk.values() if v["ticker"] == tick)
    sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json"))
    r = sub["filings"]["recent"]; rows = list(zip(r["form"], r["filingDate"], r["accessionNumber"], r["primaryDocument"]))
    for f in sub["filings"].get("files", []):  # äldre sidor
        o = json.loads(get("https://data.sec.gov/submissions/" + f["name"])); rows += list(zip(o["form"], o["filingDate"], o["accessionNumber"], o["primaryDocument"]))
    man = []; os.makedirs(f"{out}/20f", exist_ok=True); os.makedirs(f"{out}/6k", exist_ok=True)
    tw = [x for x in rows if x[0] in ("20-F", "20-F/A")][:years]
    sk = [x for x in rows if x[0] == "6-K"][:nsix]
    for form, d, acc, doc in tw:
        url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{doc}"
        p = f"{out}/20f/{form.replace('/', '')}_{d}.txt"
        if not os.path.exists(p): open(p, "w").write(text(get(url))); time.sleep(0.2)
        man.append({"form": form, "datum": d, "url": url, "fil": p})
    for form, d, acc, doc in sk:
        base = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/"
        idx = json.loads(get(base + "index.json"))["directory"]["item"]
        for it in idx:
            n = it["name"]
            # bara pressmeddelanden/bilagor ex99; hoppa över XBRL-visarsidor (R1.htm …) och avtal (ex4, ex10)
            if not re.search(r"\.htm$", n, re.I) or not re.search(r"ex(hibit)?[-_]?99", n, re.I): continue
            p = f"{out}/6k/{d}_{n.rsplit('.', 1)[0]}.txt"
            if not os.path.exists(p): open(p, "w").write(text(get(base + n))); time.sleep(0.15)
            man.append({"form": form, "datum": d, "url": base + n, "fil": p})
    json.dump({"ticker": tick, "cik": cik, "namn": sub["name"], "filer": man}, open(f"{out}/manifest_fpi.json", "w"), ensure_ascii=False, indent=1)
    print(f"{sub['name']} CIK {cik}: {len(tw)} st 20-F, {len(sk)} st 6-K, {len(man)} filer")
if __name__ == "__main__": main()
