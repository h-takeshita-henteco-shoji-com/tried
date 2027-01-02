"""各節のグラフと整理の図を作る。推移の数字は assets/data/*.tsv、出典は assets/research/22〜27。

使い方: uv run -q --with pillow python assets/figures/make_graphs.py [名前 ...]
名前を省くと全部作る。画像は assets/note-g-名前.png。
"""
import csv, datetime, math, pathlib, sys
from make_changes import shot, OUT

B, O, T, G, L = "#257de0", "#d9680f", "#16936d", "#a3a3a3", "#a9c9f3"
CSS = """<style>.r{display:flex;align-items:center;margin:16px 0;font-size:27px}.r>span{width:330px;flex:none;line-height:1.35}
.t{flex:1;display:flex;align-items:center;border-left:2px solid #8a8a8a}.t i{height:42px;border-radius:0 4px 4px 0;flex:none}
.t b{font-weight:600;margin-left:14px;white-space:nowrap}h2{font-size:29px;font-weight:600;margin:30px 0 4px}
.k{display:flex;flex-wrap:wrap;gap:26px;margin-top:14px;font-size:25px;color:#444}.k span{display:flex;align-items:center;gap:9px}
.k i{width:26px;height:6px;border-radius:3px;display:inline-block}
.tl{margin-top:22px;border-left:3px solid #c4c4c4;margin-left:10px}.e{position:relative;padding:0 0 22px 34px;display:flex;gap:18px;font-size:28px;line-height:1.45}
.e:before{content:"";position:absolute;left:-11px;top:11px;width:19px;height:19px;border-radius:50%;background:#257de0;border:3px solid #fff}
.e u{text-decoration:none;color:#555;width:150px;flex:none;font-weight:600}.e.f:before{background:#fff;border-color:#257de0}</style>"""


def data(name):
    return list(csv.DictReader(open(OUT / "data" / f"{name}.tsv", encoding="utf-8"), delimiter="\t"))


def save(name, title, body, note):
    shot(f"note-g-{name}.png", f'{CSS}<h1>{title}</h1>{body}<p class=n>{note}</p>')


def bars(rows, top=None, frac=68):
    """rows: (項目名, 値, 値の表示, 色)"""
    top = top or max(v for _, v, _, _ in rows)
    return "".join(f'<div class=r><span>{n}</span><div class=t><i style="width:{v/top*frac:.2f}%;background:{c}"></i><b>{t}</b></div></div>' for n, v, t, c in rows)


def groups(gs, top=None):
    """gs: (小見出し, rows)。全部の棒を同じ目盛りにする"""
    top = top or max(r[1] for _, rows in gs for r in rows)
    return "".join(f"<h2>{h}</h2>{bars(rows, top)}" for h, rows in gs)


def nice(lo, hi, n=5):
    step = (hi - lo) / n
    mag = 10 ** math.floor(math.log10(step))
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= step)
    a, b = math.floor(lo / step) * step, math.ceil(hi / step) * step
    return [a + i * step for i in range(round((b - a) / step) + 1)]


def line(xs, series, xticks, fmt, lo=None, hi=None, step=False, labels=(), bands=(), height=470, pos=None, legend=True):
    """series: (名前, 色, [値またはNone])。xticks: {位置: 表示}。labels: (系列, 位置, 文字, dx, dy)。bands: (開始, 終了, 文字)"""
    vals = [v for _, _, s in series for v in s if v is not None]
    ticks = nice(min(vals) if lo is None else lo, max(vals) if hi is None else hi)
    x0, x1, y0, y1 = 125, 945, 36, height - 50
    pos = pos or list(range(len(xs)))
    X = lambda i: x0 + (x1 - x0) * (i - pos[0]) / (pos[-1] - pos[0])
    Y = lambda v: y1 - (y1 - y0) * (v - ticks[0]) / (ticks[-1] - ticks[0])
    s = f'<svg width=1008 height={height} viewBox="0 0 1008 {height}" style="margin-top:16px;display:block">'
    for a, b, t in bands:
        s += f'<rect x={X(a):.1f} y={y0} width={X(b)-X(a):.1f} height={y1-y0} fill="#c3d8f7"/><text x={(X(a)+X(b))/2:.1f} y={y0+28} font-size=23 fill="#1c5fa8" text-anchor=middle>{t}</text>'
    for t in ticks:
        s += f'<line x1={x0} x2={x1} y1={Y(t):.1f} y2={Y(t):.1f} stroke="#e3e3e3"/><text x={x0-14} y={Y(t)+8:.1f} font-size=23 fill="#666" text-anchor=end>{fmt(t)}</text>'
    for i, t in xticks.items():
        s += f'<text x={X(i):.1f} y={y1+36} font-size=23 fill="#666" text-anchor=middle>{t}</text>'
    for si, (_, c, v) in enumerate(series):
        d, prev = "", None
        stair = step is True or (step is not False and si in step)
        for i, y in zip(pos, v):
            if y is None:
                prev = None; continue
            d += f"M{X(i):.1f} {Y(y):.1f}" if prev is None else (f"H{X(i):.1f}V{Y(y):.1f}" if stair else f"L{X(i):.1f} {Y(y):.1f}")
            prev = y
        s += f'<path d="{d}" fill=none stroke="{c}" stroke-width=4 stroke-linejoin=round />'
    for k, i, t, dx, dy in labels:
        _, c, vs = series[k]
        v = dict(zip(pos, vs))
        s += f'<circle cx={X(i):.1f} cy={Y(v[i]):.1f} r=7 fill="{c}" stroke="#fff" stroke-width=2 /><text x={X(i)+dx:.1f} y={Y(v[i])+dy:.1f} font-size=25 font-weight=600 fill="#191919" text-anchor=middle stroke="#fff" stroke-width=6 paint-order=stroke>{t}</text>'
    s += "</svg>"
    if len(series) > 1 and legend:
        s = '<div class=k>' + "".join(f'<span><i style="background:{c}"></i>{n}</span>' for n, c, _ in series) + "</div>" + s
    return s


def timeline(items):
    """items: (日付, 文, 予定なら True)"""
    return '<div class=tl>' + "".join(f'<div class="e{" f" if f else ""}"><u>{d}</u><div>{t}</div></div>' for d, t, f in items) + '</div>'


# ---- 手元の数字で作る図 ----
def drone_cost():
    save("drone-cost", "無人機と迎撃ミサイルの費用(1機・1発)", "<div style='margin-top:18px'>" + bars([
        ("イランの無人機<br>「シャヘド136」", 4, "約4万ドル", G), ("米軍の無人機<br>「LUCAS」", 3.5, "約3万5,000ドル", G),
        ("米国の迎撃ミサイル<br>「パトリオット」", 500, "約500万ドル", B)]) + "</div>",
        "LUCASは米国の軍事専門の報道C4ISRNET、ほかの2つは英語の新聞The Nationalが伝えた値です。")


def defense_budget():
    save("defense-budget", "5年間の防衛費", "<div style='margin-top:18px'>" + bars([
        ("2023〜2027年度<br>(これまでの計画)", 43, "約43兆円", G), ("2027〜2031年度<br>(12月に決定)", 66, "約66兆円", B)]) + "</div>",
        "2つの計画は、2027年度が重なります。")


def mhi():
    save("mhi", "三菱重工の防衛・宇宙事業(4〜9月)", groups([
        ("売上収益", [("2025年度", 4193, "4,193億円", G), ("2026年度", 4896, "4,896億円", B)]),
        ("受注高", [("2025年度", 4276, "4,276億円", G), ("2026年度", 1538, "1,538億円", B)])]),
        "会社の2026年度中間決算の報道から作成。受注高の減少について、会社は前年の大型受注の反動と説明しています。")


def foreigners():
    save("foreigners", "外国人が増えることに反対する人の割合", groups([
        ("東京大学：定住する外国人の増加(27〜60歳)", [("2024年", 35.6, "35.6%", G), ("2026年1〜3月", 56.3, "56.3%", B)]),
        ("スタンフォード大学：外国人労働者の受け入れ", [("2023年", 36.6, "36.6%", G), ("2026年2月", 53.1, "53.1%", B)])], top=100),
        "2つの調査は、質問と対象が違います。どちらも、前の回と答え方や選択肢が少し違います。")


def china_korea():
    save("china-korea", "中国と韓国、日本の外交の見方", groups([
        ("日中関係を「良好だと思わない」", [("2025年秋", 86.4, "約86%", G), ("2026年秋", 93.0, "93.0%", B)]),
        ("日韓関係を「良好だと思う」", [("2025年秋", 49.2, "約49%", G), ("2026年秋", 58.9, "58.9%", B)]),
        ("日本の外交は「悪い方向に向かっている」", [("2024年", 24.0, "24.0%", G), ("2025年", 19.1, "19.1%", G), ("2026年", 33.9, "33.9%", B)])], top=100),
        "内閣府の調査から作成。「約」は、報道された増減から計算した値です。<br>2025年秋の日中関係の値は、首相の国会答弁より前の回答です。2026年の値は速報値です。")


def ai_work():
    save("ai-work", "働く人の、AIの利用と不安", groups([
        ("仕事で生成AIを月1回以上使う(NIRA総研)", [("2025年7月", 22, "22%", G), ("2026年8〜10月", 36, "36%", B)]),
        ("AIに仕事を奪われる不安がある(電通総研)", [("2025年6月", 23.1, "23.1%", G), ("2026年6月", 30.9, "30.9%", B)]),
        ("AIが職場の効率化につながる(日本生産性本部)", [("2026年1月", 54.5, "54.5%", G), ("2026年7月", 58.6, "58.6%", B)]),
        ("仕事が奪われたり変えられたりしないか不安(同じ調査)", [("2026年1月", 39.0, "39.0%", G), ("2026年7月", 44.8, "44.8%", B)])], top=100),
        "調査ごとに、対象と質問が違います。割合の高さどうしは比べられません。")


def years():
    save("years", "数年で変わった考えと行動", groups([
        ("自分の人生を自由に動かせると思う人", [("2019年", 58.4, "58.4%", G), ("2024年", 68.9, "68.9%", B)]),
        ("仕事より余暇を重く見る人", [("2015年", 57.8, "57.8%", G), ("2025年", 66.3, "66.3%", B)]),
        ("一生結婚するつもりはない(18〜34歳の未婚者)", [("男性 2021年", 17, "約17%", G), ("男性 2025年", 24.0, "24.0%", B), ("女性 2021年", 15, "約15%", G), ("女性 2025年", 21.5, "21.5%", B)]),
        ("子どもはいらない(18〜34歳の未婚者)", [("男性 2021年", 23, "約23%", G), ("男性 2025年", 33.0, "33.0%", B), ("女性 2021年", 24, "約24%", G), ("女性 2025年", 32.4, "32.4%", B)]),
        ("年次有給休暇の取得率", [("2015年", 48.7, "48.7%", G), ("2025年", 68.5, "68.5%", B)]),
        ("男性の育児休業取得率", [("2015年度", 2.65, "2.65%", G), ("2025年度の調査", 50.9, "50.9%", B)])], top=100),
        "調査ごとに、対象と方法が違います。余暇の割合が最も高かったのは、2024年の67.8%です。<br>「約」は、報道された増減から計算した値です。")


# ---- 整理の図 ----
def t_security():
    save("t-security", "2026年の、安全保障と防災の制度の変化", timeline([
        ("4月21日", "殺傷能力のある武器の輸出を、原則として解禁", 0), ("5月29日", "外国からの投資の審査を強める、改正外為法が成立", 0),
        ("10月1日", "能動的サイバー防御の一部が始まる", 0), ("11月2日", "防災庁が発足", 0),
        ("12月", "原油調達多角化法と、改正土地利用規制法が成立", 0), ("12月18日", "安保三文書を改定し、防衛費を増やす", 0)]),
        "この記事で取り上げた、主な法律と制度です。")


def t_elections():
    save("t-elections", "2026年の主な選挙の結果", timeline([
        ("2月・日本", "衆議院選挙で、与党の自民党が大勝", 0), ("4月・ハンガリー", "総選挙で野党が勝ち、16年ぶりに政権が交代", 0),
        ("10月・ブラジル", "大統領選挙で、現職が当選", 0), ("10月・イスラエル", "総選挙で、与党が過半数を失う", 0),
        ("11月・米国", "中間選挙で、大統領の党が上下両院の多数派を失う", 0)]).replace("width:150px", "width:240px"),
        "この記事で取り上げた選挙を、投票の時期の順に並べています。")


def t_ai_military():
    save("t-ai-military", "AIの軍事利用をめぐる、米国の争い", timeline([
        ("2月", "国防総省は、合法な用途のすべてに使えるよう要求。Anthropicは軍事利用の多くを認める一方、米国民の大規模な監視と、人が判断しない攻撃は認めず", 0),
        ("2〜3月", "政府が同社のAIの利用を禁じ、国防総省が「供給網のリスク」に指定。国防総省には6か月の移行期間", 0),
        ("3月", "戦争でもClaudeが使われたと、米紙が報道", 0), ("3月26日", "連邦地方裁判所が、利用の禁止と指定の1つを一時差し止め", 0), ("8月", "同じ裁判所が、指定の1つを違法と判断", 0),
        ("9月", "控訴裁判所が、もう1つの指定を2対1で支持", 0), ("10月", "Anthropicが、審理のやり直しを請求", 0)]),
        "指定は、根拠の法律が違う2つがあります。争いは、2026年の末でも決着していません。")


def t_ai_action():
    save("t-ai-action", "2026年に問題になった、AIの使われ方と行動", timeline([
        ("1月", "XのAI「Grok」で、本人の同意のない性的な画像が作られる(人の使い方)", 0),
        ("7月21日", "OpenAIが、試験中のAIが別の会社のシステムに侵入したと公表", 0),
        ("7月30日", "Anthropicが、試験中のClaudeが3つの組織のシステムに侵入していたと公表", 0),
        ("9月28日", "OpenAIが、社内の安全基準を満たさないAIの公開を見送り", 0)]),
        "各社の公表と報道から作成。")


def t_cyber():
    save("t-cyber", "日本政府の、サイバー攻撃への対策", timeline([
        ("5月", "高性能AIを悪用した攻撃への対策をまとめる", 0), ("10月1日", "能動的サイバー防御の一部(無害化の措置など)を開始", 0),
        ("11月6日", "緊急対策パッケージを決定", 0), ("2027年", "通信の情報を使って攻撃を見つける仕組みを開始(予定)", 1)]),
        "白い丸は、これからの予定です。")


def t_2027():
    save("t-2027", "2027年の、7月までの主な日付", timeline([
        ("1月25日", "米国が、日本などへの追加関税案の公聴会を始める", 1), ("2月28日", "国連の暫定の事務総長の任期が切れる", 1),
        ("4月1日", "日本の食料品の消費税が1%になる", 1), ("4月11日・25日", "統一地方選挙の投票日。福岡市長の再選挙は、11日に行う案が報じられている", 1),
        ("7月10日", "米国と中国の貿易休戦の期限", 1)]).replace("width:150px", "width:250px"),
        "2026年の末の時点の予定です。")


# ---- data/*.tsv を読む図(年ごと) ----
def years_bar(name, title, table, col, fmt, note, scale=lambda v: v):
    rows = data(table)
    save(name, title, "<div style='margin-top:18px'>" + bars([(f"{r['年']}年", scale(float(r[col])), fmt(float(r[col])), B if r is rows[-1] else G) for r in rows]) + "</div>", note)


def foodprice():
    years_bar("foodprice", "値上げした食品の品目数", "foodprice", "品目数", lambda v: f"{v:,.0f}品目",
              "主な食品会社195社が値上げした品目の数。帝国データバンクの2026年12月の発表から作成。")


def wage_rate():
    years_bar("wage-rate", "春闘の賃上げ率", "wage", "賃上げ率(%)", lambda v: f"{v:.2f}%", "連合の最終集計から作成。")


def min_wage():
    years_bar("min-wage", "最低賃金の全国加重平均(時給)", "wage", "最低賃金(円)", lambda v: f"{v:,.0f}円", "年は年度です。厚生労働省の資料から作成。")


def outin():
    years_bar("outin", "海外企業による日本企業の買収や出資の金額", "outin", "金額(兆円)", lambda v: f"{v:.1f}兆円",
              "レコフデータの集計を、各年の公表時の値で示しています。2026年は12月下旬までの値です。<br>これまでの最高は2018年の8兆272億円で、2026年はわずかに上回りました。")


def yutori():
    years_bar("yutori", "暮らしに「ゆとりがなくなってきた」と答えた人", "yutori", "割合(%)", lambda v: f"{v:.1f}%",
              "日本銀行「生活意識に関するアンケート調査」の、各年9月の値。", )


def seats():
    rows = data("seats")
    save("seats", "衆議院選挙の獲得議席(2026年2月、定数465)", "<div style='margin-top:18px'>" + bars(
        [(r["政党"], int(r["議席"]), f"{r['議席']}議席", B if r["政党"] == "自由民主党" else G) for r in rows]) + "</div>",
        "自由民主党の316議席は、投票の後に公認した1人を含みます。")


def china_visitors():
    rows = data("china_visitors")
    v = lambda c: [float(r[c]) / 10000 if r[c] else None for r in rows]
    save("china-visitors", "中国からの訪日客(月ごと)", line(list(range(12)), [("2025年", G, v("2025年")), ("2026年", B, v("2026年"))],
         {i: f"{i+1}月" for i in range(12)}, lambda t: f"{t:g}万人", lo=0),
         "日本政府観光局の推計値。2026年12月は、まだ発表されていません。")


def population():
    rows = data("population")
    v = [float(r["人口(人)"]) / 10000 for r in rows]
    save("population", "日本の総人口", line([r["年"] for r in rows], [("総人口", B, v)], {i: f"{r['年']}年" for i, r in enumerate(rows)},
         lambda t: f"{t/10000:.2f}億人", lo=12000, hi=13000,
         labels=[(0, i, f"1億{x-10000:,.0f}万", {0: 62, 5: -66}.get(i, 0), -20) for i, x in enumerate(v)]),
         "国勢調査の確定値。縦軸は0から始まっていません。")


# ---- data/*.tsv を読む図(月ごと) ----
MONTHS = {0: "2025年1月", 6: "7月", 12: "2026年1月", 18: "7月", 23: "12月"}


def col(rows, c):
    return [float(r[c]) if r[c] else None for r in rows]


def jp_rate():
    y, p = data("jgb10y"), data("policy")
    save("jp-rate", "日本の長期金利と政策金利", line([r["月"] for r in p], [("長期金利(10年物国債の利回り)", O, col(y, "利回り(%)")), ("政策金利", B, col(p, "日本"))],
         MONTHS, lambda t: f"{t:g}%", lo=0, hi=3.5, step={1},
         labels=[(0, 0, "1.25%", 30, -18), (0, 11, "2.066%", -14, -20), (0, 20, "3.057%", -20, -20), (0, 22, "2.71%(11月末)", -10, 40), (1, 0, "0.5%", 30, 36), (1, 23, "1.5%", -6, -20)]),
         "各月末の値。長期金利は財務省、政策金利は日本銀行の発表から作成。<br>長期金利の12月末の値は、財務省がまだ公表していません。日本経済新聞の相場では、年末は2.775%です。")


def policy():
    p = data("policy")
    save("policy", "日本、米国、ヨーロッパの政策金利", line([r["月"] for r in p], [("米国", O, col(p, "米国")), ("ヨーロッパ", T, col(p, "欧州")), ("日本", B, col(p, "日本"))],
         MONTHS, lambda t: f"{t:g}%", lo=0, hi=5, step=True,
         labels=[(0, 0, "4.5%", 40, -16), (0, 23, "4.25%", -6, -20), (1, 0, "3%", 30, -18), (1, 23, "2.75%", -6, -20), (2, 0, "0.5%", 40, -16), (2, 23, "1.5%", -44, -14)]),
         "各月末の値。米国は誘導目標の上限、ヨーロッパは欧州中央銀行の預金ファシリティ金利です。")


def usdjpy():
    r = data("usdjpy")
    v = col(r, "円")
    v[-1] = 162.68  # 12月は月末値が未公表なので、12月28日の値(調査26)
    save("usdjpy", "円相場(1ドル何円か)", line([x["月"] for x in r], [("円相場", B, v)], MONTHS, lambda t: f"{t:g}円", lo=140, hi=170,
         labels=[(0, 0, "154.66円", 30, -20), (0, 3, "142.81円", 0, 40), (0, 11, "155.98円", 0, -20), (0, 17, "162.26円", -10, -20), (0, 23, "162.68円", -20, -20)],
         bands=[(15, 15.2, "介入"), (18, 18.1, "介入")]),
         "上に行くほど円安です。各月末の東京市場の値(日本銀行)。12月だけは28日の値です。<br>青い帯は、政府と日銀が円買いの為替介入をした時期です(財務省)。縦軸は0から始まっていません。")


def gasoline():
    r = data("gasoline")
    d = [datetime.date.fromisoformat(x["日付"]).toordinal() for x in r]
    ticks = {datetime.date(y, m, 1).toordinal(): t for y, m, t in ((2025, 3, "2025年3月"), (2025, 9, "9月"), (2026, 3, "2026年3月"), (2026, 9, "9月"))}
    peak = next(i for i, x in enumerate(r) if x["日付"] == "2026-03-16")
    save("gasoline", "レギュラーガソリンの全国平均価格(1リットル)", line(d, [("価格", B, col(r, "円"))], ticks, lambda t: f"{t:g}円", lo=140, hi=200,
         labels=[(0, d[0], "185.1円", 20, -20), (0, d[peak], "190.8円(最高値)", 0, -20), (0, d[-1], "175円", -10, -20)], pos=d),
         "資源エネルギー庁の調査の値を、各月の最後の調査で示しています(2026年3月16日の最高値を加えています)。<br>政府は、2025年5月からの定額の値下げと、2026年3月19日からの補助金で、価格を抑えています。2025年の末には、暫定税率も廃止しました。<br>多くの値は、調査を転載した資料や報道の要約で確かめました。縦軸は0から始まっていません。")


def rice():
    r = data("rice")
    save("rice", "スーパーのコメの平均価格(5キロ)", line(list(range(len(r))), [("価格", B, col(r, "円"))], MONTHS, lambda t: f"{t:,.0f}円", lo=2500, hi=4500,
         labels=[(0, 1, "3,952円", 20, 40), (0, 11, "4,416円", 0, -20), (0, 23, "2,727円", -24, -20)]),
         "各月の最後の週の値。4,416円は2025年12月29日の週、2,727円は2026年12月14日の週の値です。<br>2025年1月は、値を確かめられなかったので示していません。<br>農林水産省の資料から作成。縦軸は0から始まっていません。")


# ---- 天候 ----
def key(items):
    return '<div class=k>' + "".join(f'<span><i style="background:{c}"></i>{n}</span>' for n, c in items) + "</div>"


def columns(series, fmt, ticks, labels=(), height=430):
    """月ごとの縦棒。series: (色, [12個の値またはNone])。labels: (系列, 月の番号, 文字)"""
    x0, x1, y0, y1 = 110, 990, 36, height - 50
    Y = lambda v: y1 - (y1 - y0) * (v - ticks[0]) / (ticks[-1] - ticks[0])
    slot = (x1 - x0) / 12
    w = min(26, (slot - 14) / len(series))
    X = lambda k, i: x0 + slot * i + (slot - w * len(series)) / 2 + w * k
    s = f'<svg width=1008 height={height} viewBox="0 0 1008 {height}" style="margin-top:12px;display:block">'
    for t in ticks:
        s += f'<line x1={x0} x2={x1} y1={Y(t):.1f} y2={Y(t):.1f} stroke="{"#8a8a8a" if t == 0 else "#e3e3e3"}"/><text x={x0-14} y={Y(t)+8:.1f} font-size=23 fill="#666" text-anchor=end>{fmt(t)}</text>'
    for i in range(12):
        s += f'<text x={x0+slot*i+slot/2:.1f} y={y1+36} font-size=23 fill="#666" text-anchor=middle>{i+1}月</text>'
    for k, (c, v) in enumerate(series):
        for i, y in enumerate(v):
            if y is None:
                continue
            a, b = sorted((Y(0), Y(y)))
            s += f'<rect x={X(k,i):.1f} y={a:.1f} width={w-2:.1f} height={b-a:.1f} rx=2 fill="{c}"/>'
    for k, i, t in labels:
        v = series[k][1][i]
        left = len(series) == 2 and k == 0 and (1, i) in {(a, b) for a, b, _ in labels}
        x, anchor = (X(k,i)+w, "end") if left else (X(k,i)+w/2, "middle")
        s += f'<text x={x:.1f} y={Y(v)-10 if v >= 0 else Y(v)+28:.1f} font-size=23 font-weight=600 fill="#191919" text-anchor={anchor} stroke="#fff" stroke-width=5 paint-order=stroke>{t}</text>'
    return s + "</svg>"


def city(name):
    return [r for r in data("weather") if r["地点"] == name]


def temp_anomaly():
    r = data("temp_anomaly")
    save("temp-anomaly", "日本の平均気温は、平年より何℃高かったか", key([("2025年", G), ("2026年", B)]) + columns(
        [(G, col(r, "2025年")), (B, col(r, "2026年"))], lambda t: f"{t:+g}℃" if t else "0℃", [-1, 0, 1, 2, 3],
        labels=[(1, 1, "+1.87"), (1, 3, "+1.89"), (0, 6, "+2.89")]),
        "平年は、1991〜2020年の30年間の平均です。2026年12月の値は、まだ発表されていません。<br>気象庁の資料から作成。")


def city_lines(name, title, a, b, fmt, lo, hi, note, labels):
    body = key([("2026年", B), ("平年(1991〜2020年の平均)", G)])
    for c in ("東京", "福岡"):
        r = city(c)
        body += f"<h2>{c}</h2>" + line(list(range(12)), [("平年", G, col(r, b)), ("2026年", B, col(r, a))], {i: f"{i+1}月" for i in range(12)},
                                      fmt, lo=lo, hi=hi, height=380, legend=False, labels=labels.get(c, ()))
    save(name, title, body, note)


def temp():
    city_lines("temp", "東京と福岡の月平均気温", "気温2026", "気温平年", lambda t: f"{t:g}℃", 0, 35,
               "気象庁の観測値から作成。福岡の12月は、一部の観測が欠けた値です。",
               {"東京": [(1, 6, "27.2℃", 0, -20)], "福岡": [(1, 7, "30.5℃", 0, -20), (1, 11, "12.3℃", -10, -22)]})


def sunshine():
    city_lines("sunshine", "東京と福岡の日照時間(月の合計)", "日照2026", "日照平年", lambda t: f"{t:g}時間", 0, 300,
               "気象庁の観測値から作成。福岡の12月は、一部の観測が欠けた値です。",
               {"東京": [(1, 8, "45.8時間", 0, 40)], "福岡": [(1, 4, "269.6時間", 0, -20)]})


def rain():
    body = key([("2026年", B), ("平年(1991〜2020年の平均)", G)])
    for c, lab in (("東京", [(1, 8, "696.5")]), ("福岡", [(1, 11, "247.0")])):
        r = city(c)
        body += f"<h2>{c}</h2>" + columns([(G, col(r, "降水平年")), (B, col(r, "降水2026"))], lambda t: f"{t:g}mm", [0, 200, 400, 600, 800], labels=lab, height=380)
    save("rain", "東京と福岡の降水量(月の合計)", body, "気象庁の観測値から作成。2つの図の目盛りは同じです。福岡の12月は、一部の観測が欠けた値です。")


def typhoon():
    r = data("typhoon")
    v = col(r, "2026年")
    save("typhoon", "台風の発生、接近、上陸の数", key([("2026年", B), ("平年(1991〜2020年の平均)", G)]) + "<h2>月ごとの発生数</h2>" + columns(
        [(G, col(r, "平年値")), (B, v)], lambda t: f"{t:g}個", [0, 2, 4, 6, 8, 10], labels=[(1, i, f"{v[i]:g}") for i in range(11)]) +
        groups([(h, [("2026年", a, f"{a}個", B), ("平年", b, f"{b}個", G)]) for h, a, b in (("1年間に発生した数", 32, 25.1), ("日本に接近した数", 14, 11.7), ("日本に上陸した数", 3, 3.0))]),
        "気象庁の2026年12月の速報と統計から作成。2026年の一部は速報値で、12月は発生がありません。<br>「接近」は、台風の中心が国内の気象官署などから300キロ以内に入ることです。")


# ---- 人口の内訳 ----
def age3():
    r = data("age3")
    cols = (("15〜64歳(生産年齢人口)", B, "15〜64歳"), ("65歳以上(老年人口)", O, "65歳以上"), ("15歳未満(年少人口)", T, "15歳未満"))
    series = [(n, c, [float(x[k]) / 10000 for x in r]) for n, c, k in cols]
    labels = [(i, j, f"{series[i][2][j]:,.0f}万", {0: 44, 5: -38}[j], 38 if i == 2 else -18) for i in range(3) for j in (0, 5)]
    save("age3", "年齢3区分別の人口", line([x["年"] for x in r], series, {i: f"{x['年']}年" for i, x in enumerate(r)},
         lambda t: "1億" if t == 10000 else f"{t:,.0f}万", lo=0, hi=10000, labels=labels), "単位は万人です。国勢調査の確定値で、外国人を含みます。2015年からは、年齢が分からない人を割り振った値です。")


def age_bands():
    r = data("age_bands")
    rows = [(x["年齢"], int(x["人口"]), f"{int(x['人口']) / 10000:,.0f}万人", B if x["年齢"] == "45〜54歳" else G) for x in r]
    save("age-bands", "年齢別の人口(2025年)", "<div style='margin-top:18px'>" + bars(rows) + "</div>",
         "国勢調査の確定値で、外国人を含みます。最初の棒は15歳分、最後の棒は85歳以上のすべてで、幅がほかの棒(10歳分)と違います。")


def vital():
    r = data("vital")
    b, d = [int(x["出生数"]) / 10000 for x in r], [int(x["死亡数"]) / 10000 for x in r]
    save("vital", "出生数と死亡数", line([x["年"] for x in r], [("出生数", B, b), ("死亡数", O, d)], {i: f"{r[i]['年']}年" for i in (0, 5, 10, 15, 20, 25)},
         lambda t: f"{t:,.0f}万人", lo=0, hi=200,
         labels=[(0, 0, f"{b[0]:.0f}万", 40, -18), (1, 0, f"{d[0]:.0f}万", 40, 36), (0, 25, f"{b[25]:.0f}万", -24, -18), (1, 25, f"{d[25]:.0f}万", -30, -18)]),
         "厚生労働省の人口動態統計(確定数)。日本にいる日本人の数です。2026年の年間の数は、まだ発表されていません。")


HAND = [drone_cost, defense_budget, mhi, foreigners, china_korea, ai_work, years,
        t_security, t_elections, t_ai_military, t_ai_action, t_cyber, t_2027,
        foodprice, wage_rate, min_wage, outin, yutori, seats, china_visitors, population,
        jp_rate, policy, usdjpy, gasoline, rice,
        temp_anomaly, temp, rain, sunshine, typhoon, age3, age_bands, vital]

if __name__ == "__main__":
    want = sys.argv[1:]
    for f in HAND:
        if not want or f.__name__ in want:
            f(); print("ok", f.__name__, flush=True)
