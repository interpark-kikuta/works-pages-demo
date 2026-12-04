"""Works から届いたお知らせを data/news.json に反映し、site/index.html を作る。

届く client_payload の例:
  {"event":"regist","app_key":"NEWSDEMO","record_ids":[3],
   "records":[{"id":3,"タイトル":"…","本文":"…","公開日":"2026/12/04","公開":"公開する"}]}
- 削除（event=delete）のときは record_ids のお知らせを消す
- 「公開」にチェックがないお知らせは載せない（既にあれば消す）
- テスト送信（event=test）はサンプル値なので何もしない
- source（例 "test"）があれば "test-3" のように別キーにして、環境ごとの番号が混ざらないようにする
"""
import html, json, os, pathlib, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "news.json"
SITE = ROOT / "site"

news = json.loads(DATA.read_text(encoding="utf-8") or "{}")
ev = json.loads(os.environ.get("PAYLOAD") or "null") or {}

event = ev.get("event", "")
ids = [str(i) for i in ev.get("record_ids") or []]
records = {str(r.get("id")): r for r in ev.get("records") or [] if isinstance(r, dict)}

source = str(ev.get("source") or "").strip()
if event == "test":
    ids = []

for i in ids:
    r = records.get(i)
    key = f"{source}-{i}" if source else i
    if event == "delete" or r is None or "公開する" not in (r.get("公開") or ""):
        news.pop(key, None)
    else:
        news[key] = {k: r.get(k, "") for k in ("タイトル", "本文", "公開日")}

DATA.write_text(json.dumps(news, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")

items = sorted(news.items(), key=lambda kv: (kv[1].get("公開日") or "", int(kv[0].rsplit("-", 1)[-1])), reverse=True)
rows = "\n".join(
    f'<article><time>{html.escape(n.get("公開日") or "")}</time>'
    f'<h2>{html.escape(n.get("タイトル") or "（無題）")}</h2>'
    f'<p>{html.escape(n.get("本文") or "").replace(chr(10), "<br>")}</p></article>'
    for _, n in items
) or '<p class="empty">お知らせはまだありません。</p>'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y/%m/%d %H:%M")

SITE.mkdir(exist_ok=True)
(SITE / "index.html").write_text(f"""<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>お知らせ（デモ）</title>
<style>
body{{margin:0;font-family:system-ui,-apple-system,"Hiragino Sans",sans-serif;background:#f5f6f8;color:#222}}
header{{background:#1f6feb;color:#fff;padding:20px 16px}}
header h1{{margin:0;font-size:22px}} header p{{margin:4px 0 0;font-size:13px;opacity:.85}}
main{{max-width:760px;margin:0 auto;padding:16px}}
article{{background:#fff;border-radius:8px;padding:16px;margin-bottom:12px;box-shadow:0 1px 2px rgba(0,0,0,.08)}}
time{{font-size:13px;color:#666}} h2{{margin:4px 0 8px;font-size:18px}} article p{{margin:0;line-height:1.7}}
.empty{{color:#666}} footer{{text-align:center;font-size:12px;color:#888;padding:16px}}
</style></head><body>
<header><h1>お知らせ</h1><p>サスケWorks で登録・更新すると自動で反映されます（デモ）</p></header>
<main>
{rows}
</main>
<footer>最終更新 {now}（{len(items)} 件）</footer>
</body></html>
""", encoding="utf-8")
print(f"event={event} ids={ids} total={len(items)}")
