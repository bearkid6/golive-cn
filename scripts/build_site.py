#!/usr/bin/env python3
"""Generate docs/index.html from data/*.json. No third-party libraries."""

from __future__ import annotations

import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DOCS = ROOT / "docs"
README = ROOT / "README.md"

REQUIRED_PAYMENT_FIELDS = (
    "id",
    "region",
    "name",
    "entity_tags",
    "verification_status",
    "entity",
    "fee",
    "limits",
    "payout",
    "threshold",
    "risk",
    "fit",
    "sources",
)


def load_json(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def status_label(status: str) -> str:
    return {"verified": "已核实", "partial": "部分核实", "unverified": "未核实"}.get(
        status, status
    )


def paragraphs(items: list[str]) -> str:
    return "\n".join(f"<p>{esc(item)}</p>" for item in items)


def source_list(sources: list[dict]) -> str:
    rows = []
    for source in sources:
        note = source.get("note")
        extra = f"<span class=\"source-note\">{esc(note)}</span>" if note else ""
        rows.append(
            "<li>"
            f"<a href=\"{esc(source['url'])}\">{esc(source['title'])}</a>"
            f"<span class=\"checked\">核对 {esc(source['checked_at'])}</span>"
            f"{extra}</li>"
        )
    return "<ul class=\"sources\">" + "\n".join(rows) + "</ul>"


def clip(text: str, limit: int = 72) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    return text[: limit - 1] + "…"


def validate(meta: dict, filing: dict, payments: dict, faq: dict, risks: dict, flowchart: str) -> list[str]:
    errors: list[str] = []
    if meta.get("checked_at") != "2026-12-17":
        errors.append("meta.checked_at 与本次核对日不一致")
    seen: set[str] = set()
    for method in payments["methods"]:
        for field in REQUIRED_PAYMENT_FIELDS:
            if field not in method or method[field] in ("", [], None):
                errors.append(f"{method.get('id')} 缺少 {field}")
        if method["id"] in seen:
            errors.append(f"重复 id {method['id']}")
        seen.add(method["id"])
        if method["verification_status"] not in {"verified", "partial", "unverified"}:
            errors.append(f"{method['id']} 核实状态无效")
        if method["region"] not in {"cn", "overseas"}:
            errors.append(f"{method['id']} region 无效")
        for source in method["sources"]:
            if not str(source.get("url", "")).startswith("https://"):
                errors.append(f"{method['id']} 来源不是 https")
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", source.get("checked_at", "")):
                errors.append(f"{method['id']} checked_at 格式不对")
    for row in filing["rows"]:
        if row["verification_status"] not in {"verified", "partial", "unverified"}:
            errors.append(f"备案行 {row['id']} 状态无效")
    for source in filing["sources"] + risks["sources"]:
        if not source["url"].startswith("https://") and not source["url"].startswith("http://"):
            errors.append(f"来源协议不对: {source['url']}")
    if "四方" not in risks["title"]:
        errors.append("风险文件标题缺少四方")
    if "接入" in "".join(risks["what_it_refers_to"]) and "不写" not in "".join(risks["what_it_refers_to"]):
        errors.append("风险文件不应展开接法")
    if "flowchart TD" not in flowchart:
        errors.append("流程图不是 flowchart")
    readme = README.read_text(encoding="utf-8") if README.exists() else ""
    block = re.search(r"```mermaid\n(.*?)```", readme, re.S)
    if not block:
        errors.append("README 缺少 mermaid 代码块")
    elif block.group(1).strip() != flowchart.strip():
        errors.append("README 的 Mermaid 与 data/flowchart.mmd 不一致")
    for item in faq["items"]:
        if not item["question"] or not item["answer"]:
            errors.append("FAQ 有空条目")
    return errors


CSS = r"""
:root {
  --bg: #f3efe6;
  --paper: #fffdf8;
  --ink: #1c1915;
  --muted: #5f584e;
  --line: #e3d7c6;
  --green: #0f5c4c;
  --green-ink: #08382e;
  --green-soft: #e6f3ee;
  --warn: #8c2f1b;
  --warn-soft: #f8ebe4;
  --amber: #8a5a12;
  --amber-soft: #f8f1dc;
  --shadow: 0 12px 40px rgba(60, 42, 20, 0.06);
  color-scheme: light;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  background:
    radial-gradient(1200px 420px at 90% -10%, rgba(15, 92, 76, 0.08), transparent 60%),
    var(--bg);
  color: var(--ink);
  font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", "Source Han Sans SC", "Microsoft YaHei", "WenQuanYi Micro Hei", sans-serif;
  font-size: 17px;
  line-height: 1.75;
  text-wrap: pretty;
}
a { color: var(--green-ink); text-underline-offset: 0.18em; }
a:hover { color: var(--green); }
.skip {
  position: absolute; left: 12px; top: -40px; background: var(--ink); color: white; padding: 8px 12px;
}
.skip:focus { top: 12px; z-index: 5; }
.wrap { width: min(1120px, calc(100% - 32px)); margin: 0 auto; }
.banner {
  background: var(--warn);
  color: #fff8f4;
  font-size: 0.95rem;
}
.banner .wrap { padding: 12px 0; }
.banner strong { font-weight: 700; }
.banner a { color: #fff; }
.topnav {
  position: sticky; top: 0; z-index: 4;
  background: rgba(243, 239, 230, 0.92);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--line);
}
.topnav .wrap { display: flex; gap: 14px 18px; align-items: center; min-height: 52px; overflow-x: auto; }
.topnav a { color: var(--ink); text-decoration: none; white-space: nowrap; font-size: 0.95rem; }
.topnav a:hover { color: var(--green); }
.hero { padding: 42px 0 12px; }
.kicker {
  display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
  color: var(--muted); font-size: 0.92rem; margin-bottom: 12px;
}
.pill {
  display: inline-flex; align-items: center; border-radius: 999px;
  padding: 2px 10px; background: var(--green-soft); color: var(--green-ink); font-size: 0.82rem;
}
h1 {
  font-family: "Songti SC", "Noto Serif SC", "Source Han Serif SC", "STSong", "SimSun", serif;
  font-weight: 600; font-size: clamp(2rem, 4.4vw, 3.15rem);
  line-height: 1.22; letter-spacing: 0.01em; margin: 0 0 12px;
}
.lede { font-size: 1.12rem; max-width: 40rem; margin: 0; }
.quick { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin: 28px 0 8px; }
.quick a {
  display: block; background: var(--paper); border: 1px solid var(--line); border-radius: 14px;
  padding: 14px 14px 12px; text-decoration: none; color: var(--ink); min-height: 108px;
  box-shadow: var(--shadow);
}
.quick a:hover { border-color: var(--green); }
.quick small { display: block; color: var(--muted); font-size: 0.82rem; margin-bottom: 6px; }
.quick strong { display: block; font-weight: 650; line-height: 1.45; }
section { padding: 28px 0 8px; }
h2 {
  font-size: 1.55rem; line-height: 1.35; margin: 0 0 8px;
  font-family: "Songti SC", "Noto Serif SC", "Source Han Serif SC", "STSong", serif;
  font-weight: 600;
}
h3 { font-size: 1.08rem; margin: 0 0 8px; line-height: 1.45; }
.prose { max-width: 46rem; }
.prose p, .card p { margin: 0 0 0.8em; }
.panel {
  background: var(--paper); border: 1px solid var(--line); border-radius: 16px; padding: 16px 18px;
}
.steps { margin: 12px 0 0; padding-left: 1.2em; }
.steps li { margin: 0.35em 0; }
.mermaid-box { margin-top: 16px; overflow-x: auto; background: var(--paper); border: 1px solid var(--line); border-radius: 16px; padding: 12px; }
.scroll { overflow-x: auto; border: 1px solid var(--line); border-radius: 16px; background: var(--paper); }
table { border-collapse: collapse; width: 100%; min-width: 920px; font-size: 0.92rem; line-height: 1.55; }
th, td { border-bottom: 1px solid var(--line); padding: 12px 14px; vertical-align: top; text-align: left; }
th { background: #f7f1e6; font-weight: 650; position: sticky; top: 0; }
td:first-child, th:first-child { position: sticky; left: 0; background: #fffdf8; min-width: 180px; z-index: 1; }
th:first-child { background: #f7f1e6; z-index: 2; }
.hint { color: var(--muted); font-size: 0.88rem; margin: 8px 0 12px; }
.filters { display: flex; flex-wrap: wrap; gap: 8px; margin: 14px 0; }
.filters button, .search {
  border: 1px solid var(--line); background: var(--paper); color: var(--ink);
  border-radius: 999px; padding: 6px 12px; font: inherit; cursor: pointer;
}
.filters button[aria-pressed="true"] { background: var(--green); color: white; border-color: var(--green); }
.search { border-radius: 12px; min-width: min(100%, 240px); }
.cards { display: grid; gap: 14px; }
.card { border: 1px solid var(--line); background: var(--paper); border-radius: 16px; padding: 16px 18px 8px; }
.card header { display: flex; justify-content: space-between; gap: 12px; align-items: flex-start; }
.badge { flex: none; border-radius: 999px; padding: 2px 10px; font-size: 0.8rem; background: var(--green-soft); color: var(--green-ink); }
.badge.partial { background: var(--amber-soft); color: var(--amber); }
.badge.unverified { background: var(--warn-soft); color: var(--warn); }
dl { display: grid; grid-template-columns: 7.5em 1fr; gap: 6px 12px; margin: 10px 0 4px; }
dt { color: var(--muted); }
dd { margin: 0; }
.risk-box { border: 1px solid #e2b2a4; background: var(--warn-soft); border-radius: 16px; padding: 16px 18px; }
.risk-box h2, .risk-box h3 { color: var(--warn); }
details { border-top: 1px solid var(--line); padding: 10px 0; }
details:first-of-type { border-top: 0; }
summary { cursor: pointer; font-weight: 650; }
summary:focus-visible, button:focus-visible, a:focus-visible { outline: 2px solid var(--green); outline-offset: 2px; }
.pain { color: var(--muted); font-size: 0.92rem; }
footer { margin: 36px 0 48px; color: var(--muted); font-size: 0.92rem; }
.sources { padding-left: 1.2em; }
.sources li { margin: 0.35em 0; }
.checked, .source-note { display: block; color: var(--muted); font-size: 0.85rem; }
.count { color: var(--muted); font-size: 0.92rem; }
@media (max-width: 860px) {
  .quick { grid-template-columns: 1fr 1fr; }
  dl { grid-template-columns: 1fr; gap: 0 0; }
  dt { margin-top: 8px; }
  body { font-size: 16.5px; }
}
@media (max-width: 560px) {
  .quick { grid-template-columns: 1fr; }
  .wrap { width: min(1120px, calc(100% - 20px)); }
}
@media print {
  .topnav, .filters, .banner { position: static; }
  details { break-inside: avoid; }
  details[open] summary ~ * { display: block; }
}
"""


def render(meta, filing, payments, faq, risks, flowchart: str) -> str:
    quick = """
    <div class="quick">
      <a href="#filing"><small>服务器在国内</small><strong>先看要不要 ICP 备案</strong></a>
      <a href="#pay-wechat-virtual-individual"><small>个人小程序卖功能</small><strong>看虚拟支付的限额和费率</strong></a>
      <a href="#payments"><small>没有营业执照</small><strong>看哪些渠道写了个人主体</strong></a>
      <a href="#risks"><small>有人推荐代收</small><strong>灰色方案只有风险说明</strong></a>
    </div>
    """
    filing_rows = []
    for row in filing["rows"]:
        filing_rows.append(
            "<tr>"
            f"<th scope=\"row\">{esc(row['situation'])}</th>"
            f"<td>{esc(row['icp'])}</td>"
            f"<td>{esc(row['gongan'])}</td>"
            f"<td>{esc(row['license'])}<div class=\"checked\">{esc(status_label(row['verification_status']))}</div></td>"
            "</tr>"
        )
    pay_rows = []
    cards = []
    for method in payments["methods"]:
        badge = status_label(method["verification_status"])
        pay_rows.append(
            "<tr>"
            f"<th scope=\"row\"><a href=\"#pay-{esc(method['id'])}\">{esc(method['name'])}</a></th>"
            f"<td>{esc(clip(method['entity']))}</td>"
            f"<td>{esc(clip(method['fee'], 96))}</td>"
            f"<td>{esc(clip(method['limits'], 80))}</td>"
            f"<td>{esc(clip(method['payout'], 80))}</td>"
            f"<td>{esc(badge)}</td>"
            "</tr>"
        )
        fields = [
            ("主体要求", method["entity"]),
            ("费率", method["fee"]),
            ("限额", method["limits"]),
            ("提现", method["payout"]),
            ("门槛", method["threshold"]),
            ("冻结与风控", method["risk"]),
            ("适合什么情况", method["fit"]),
        ]
        dts = "\n".join(f"<dt>{esc(label)}</dt><dd>{esc(value)}</dd>" for label, value in fields)
        tags = " ".join(method["entity_tags"])
        cards.append(
            f"<article class=\"card\" id=\"pay-{esc(method['id'])}\" data-region=\"{esc(method['region'])}\" "
            f"data-entities=\"{esc(','.join(method['entity_tags']))}\" data-name=\"{esc(method['name'])}\">"
            "<header>"
            f"<h3>{esc(method['name'])}</h3>"
            f"<span class=\"badge {esc(method['verification_status'])}\">{esc(badge)}</span>"
            "</header>"
            f"<dl>{dts}</dl>"
            "<h4>官方页面</h4>"
            f"{source_list(method['sources'])}"
            f"<span class=\"filter-meta\" hidden>{esc(tags)}</span>"
            "</article>"
        )
    faq_html = []
    for item in faq["items"]:
        pain = ""
        if item.get("pain"):
            pain = (
                f"<p class=\"pain\">讨论里的原问题：{esc(item['pain'])} "
                f"<a href=\"{esc(item['pain_url'])}\">来源帖</a>。回答不把帖子当成法规。</p>"
            )
        faq_html.append(
            "<details>"
            f"<summary>{esc(item['question'])}</summary>"
            f"{pain}{paragraphs(item['answer'])}"
            "</details>"
        )
    risk_items = "".join(f"<li>{esc(item)}</li>" for item in risks["what_it_refers_to"])
    risk_body = "".join(f"<li>{esc(item)}</li>" for item in risks["risks"])
    steps = """
    <ol class="steps">
      <li>写清产品放在哪、服务器在哪、收不收费、你是个人还是个体户或公司。</li>
      <li>自有网站且解析在内地：看非经营性 ICP 备案。解析在境外：看接入商帮助里「通常不做 ICP 备案」那一句，同时看公安备案的不同说法。</li>
      <li>微信小程序：按微信备案指引办理，不要用网站备案代替。</li>
      <li>收费时只对照主体对得上的收款条目，并打开该条的官方链接。</li>
      <li>费率若同时写着标准费率和当前优惠，预算按可能恢复的标准费率来留余量。</li>
      <li>四方、易支付、个人码聚合不要接入。本节没有做法。</li>
    </ol>
    """
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(meta['title'])}</title>
  <meta name="description" content="{esc(meta['one_liner'])}">
  <link rel="canonical" href="{esc(meta['site_url'])}">
  <style>{CSS}</style>
</head>
<body>
  <a class="skip" href="#main">跳到正文</a>
  <div class="banner">
    <div class="wrap"><strong>非法律、财务或税务建议。</strong> {esc(meta['disclaimer'])}</div>
  </div>
  <nav class="topnav" aria-label="页内">
    <div class="wrap">
      <a href="#decision">决策</a>
      <a href="#filing">备案</a>
      <a href="#payments">收款</a>
      <a href="#faq">问题</a>
      <a href="#risks">灰色方案</a>
      <a href="#sources">来源</a>
      <a href="{esc(meta['repo_url'])}">仓库</a>
    </div>
  </nav>
  <header class="hero">
    <div class="wrap">
      <div class="kicker"><span class="pill">核对日期 {esc(meta['checked_at'])}</span><span>版本 {esc(meta['version'])}</span></div>
      <h1>{esc(meta['title'])}</h1>
      <p class="lede">{esc(meta['one_liner'])}</p>
      <p class="prose">{esc(meta['audience'])}</p>
      {quick}
    </div>
  </header>
  <main id="main">
    <section id="decision">
      <div class="wrap">
        <h2>怎么选</h2>
        <div class="prose">
          <p>图和下面六步是同一条路径。图用 Mermaid 绘制，不依赖外网字体。看不清图时直接读步骤。</p>
        </div>
        {steps}
        <div class="mermaid-box">
          <pre class="mermaid">{esc(flowchart.strip())}</pre>
        </div>
      </div>
    </section>
    <section id="filing">
      <div class="wrap">
        <h2>要不要备案</h2>
        <div class="prose">{paragraphs(filing['intro'])}</div>
        <p class="hint">表格可以横向滑动，首列会停在左侧。</p>
        <div class="scroll">
          <table class="matrix">
            <thead><tr>{''.join(f'<th scope="col">{esc(col)}</th>' for col in filing['columns'])}</tr></thead>
            <tbody>{''.join(filing_rows)}</tbody>
          </table>
        </div>
        <h3>备案部分用到的页面</h3>
        {source_list(filing['sources'])}
      </div>
    </section>
    <section id="payments">
      <div class="wrap">
        <h2>收款方式</h2>
        <div class="prose"><p>{esc(payments['intro'])}</p></div>
        <div class="filters" role="toolbar" aria-label="筛选收款方式">
          <button type="button" data-filter="all" aria-pressed="true">全部</button>
          <button type="button" data-filter="cn" aria-pressed="false">国内</button>
          <button type="button" data-filter="overseas" aria-pressed="false">海外</button>
          <button type="button" data-filter="individual" aria-pressed="false">个人可看</button>
          <button type="button" data-filter="licensed" aria-pressed="false">个体户或公司</button>
          <input class="search" id="pay-search" type="search" placeholder="搜索名称" aria-label="搜索收款方式">
        </div>
        <p class="count" id="pay-count"></p>
        <div class="scroll">
          <table>
            <thead>
              <tr>
                <th scope="col">方式</th><th scope="col">主体</th><th scope="col">费率</th>
                <th scope="col">限额</th><th scope="col">提现</th><th scope="col">核实</th>
              </tr>
            </thead>
            <tbody id="pay-table">{''.join(pay_rows)}</tbody>
          </table>
        </div>
        <div class="cards" id="pay-cards">{''.join(cards)}</div>
      </div>
    </section>
    <section id="faq">
      <div class="wrap">
        <h2>常见问题</h2>
        <div class="panel prose">{''.join(faq_html)}</div>
      </div>
    </section>
    <section id="risks">
      <div class="wrap">
        <div class="risk-box prose">
          <h2>{esc(risks['title'])}</h2>
          <p><strong>{esc(risks['stance'])}</strong></p>
          <h3>这几个词在说什么</h3>
          <ul>{risk_items}</ul>
          <h3>要知道的风险</h3>
          <ul>{risk_body}</ul>
          {source_list(risks['sources'])}
        </div>
      </div>
    </section>
    <section id="sources">
      <div class="wrap prose">
        <h2>数据和更新</h2>
        <p>正文由 <code>data/*.json</code> 生成。改费率时先改数据文件里的 <code>source_url</code> 和 <code>checked_at</code>，再运行 <code>python3 scripts/build_site.py</code>。贡献方式和过时信息的议题模板见仓库里的 CONTRIBUTING。</p>
        <p>内容以 <a href="https://creativecommons.org/licenses/by-sa/4.0/deed.zh">CC BY-SA 4.0</a> 授权。生成脚本和本页里的筛选脚本以 MIT 授权，见仓库 <code>LICENSE-MIT</code>。</p>
      </div>
    </section>
  </main>
  <footer>
    <div class="wrap">核对日期 {esc(meta['checked_at'])}。页面不是作者的亲身经验。官方页面和本页不一致时，以官方为准。</div>
  </footer>
  <script src="vendor/mermaid.min.js"></script>
  <script>
    mermaid.initialize({{ startOnLoad: true, theme: "neutral", securityLevel: "strict", fontFamily: "PingFang SC, Microsoft YaHei, sans-serif" }});
    const buttons = Array.from(document.querySelectorAll(".filters button"));
    const cards = Array.from(document.querySelectorAll("#pay-cards .card"));
    const rows = Array.from(document.querySelectorAll("#pay-table tr"));
    const search = document.getElementById("pay-search");
    const count = document.getElementById("pay-count");
    let active = "all";
    function show(card) {{
      const region = card.dataset.region;
      const entities = card.dataset.entities.split(",");
      const name = card.dataset.name;
      const q = search.value.trim();
      const regionOk = active === "all" || active === region || entities.includes(active);
      const textOk = !q || name.includes(q);
      return regionOk && textOk;
    }}
    function apply() {{
      let visible = 0;
      cards.forEach((card, index) => {{
        const ok = show(card);
        card.hidden = !ok;
        rows[index].hidden = !ok;
        if (ok) visible += 1;
      }});
      count.textContent = "显示 " + visible + " / " + cards.length + " 种";
    }}
    buttons.forEach((button) => {{
      button.addEventListener("click", () => {{
        active = button.dataset.filter;
        buttons.forEach((item) => item.setAttribute("aria-pressed", item === button ? "true" : "false"));
        apply();
      }});
    }});
    search.addEventListener("input", apply);
    apply();
  </script>
</body>
</html>
"""


def main() -> int:
    meta = load_json("meta.json")
    filing = load_json("filing.json")
    payments = load_json("payments.json")
    faq = load_json("faq.json")
    risks = load_json("risks.json")
    flowchart = (DATA / "flowchart.mmd").read_text(encoding="utf-8")
    check_only = "--check" in sys.argv
    errors = validate(meta, filing, payments, faq, risks, flowchart) if README.exists() or check_only else []
    page = render(meta, filing, payments, faq, risks, flowchart)
    target = DOCS / "index.html"
    if check_only:
        current = target.read_text(encoding="utf-8") if target.exists() else ""
        if current != page:
            errors.append("docs/index.html 与数据不一致，请重新运行 python3 scripts/build_site.py")
        if errors:
            print("\n".join(errors))
            return 1
        print("ok")
        return 0
    if errors and README.exists():
        print("\n".join(errors), file=sys.stderr)
    target.write_text(page, encoding="utf-8")
    print(f"wrote {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
