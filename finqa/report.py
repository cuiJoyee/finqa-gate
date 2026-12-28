"""A static, self-contained HTML report with filter and drill-down."""
from html import escape
import json
def render_report(runs):
    html="""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>FinQA Gate | 金融 AI 质量门禁</title><style>
:root{color-scheme:light;--ink:#153a37;--muted:#59716d;--card:#fff;--bg:#f2f7f5;--good:#14764f;--bad:#a53242}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 system-ui,-apple-system,'Segoe UI','Microsoft YaHei',sans-serif}
main{max-width:1250px;margin:auto;padding:36px 28px 60px}h1{font-size:36px;letter-spacing:-1.3px;line-height:1.2;margin:14px 0}h2{font-size:21px;margin:0 0 16px}.cap{font-size:11px;text-transform:uppercase;letter-spacing:2px;font-weight:800;color:#438678}
.lead{color:var(--muted);max-width:780px}.notice{border-left:4px solid #57978b;background:#e4f0ec;padding:12px 16px;border-radius:5px;margin:20px 0}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px;margin:26px 0}
.card,section{background:white;border:1px solid #d6e3de;border-radius:16px;padding:20px;box-shadow:0 4px 14px rgba(20,55,45,.035)}
.metric{font-size:42px;font-weight:800;letter-spacing:-1.5px}.good{color:var(--good)}.bad{color:var(--bad)}.pill{display:inline-block;border-radius:20px;padding:4px 12px;font-weight:700;font-size:12px}.good.pill{background:#e2f5e8}.bad.pill{background:#ffe7e9}
label{font-size:13px;font-weight:700;display:flex;flex-direction:column;gap:4px}select,input{padding:9px;color:var(--ink);background:#fff;border:1px solid #c2d6d0;border-radius:8px;font:inherit}
.filters{display:flex;gap:10px;flex-wrap:wrap;align-items:end;margin-bottom:16px}input{width:260px;max-width:100%}.hint{font-size:12px;color:var(--muted)}
details{margin:8px 0;border:1px solid #e0e9e6;border-radius:10px;padding:12px 14px}summary{cursor:pointer;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.badge{background:#eef4f1;padding:2px 8px;border-radius:12px;font-size:12px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr));gap:12px}.grid>div{min-width:0}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:12px/1.55 ui-monospace,Consolas,monospace;background:#f3f7f5;border-radius:8px;padding:12px;max-height:410px;overflow:auto;color:#16403a}
.fail{background:#fff1f1;padding:9px 13px;border-radius:8px;color:var(--bad);margin:8px 0}.mono{font-family:ui-monospace,Consolas,monospace;font-size:13px}footer{font-size:12px;color:var(--muted);margin-top:20px}
@media(max-width:600px){main{padding:20px 12px 35px}h1{font-size:28px}.card,section{padding:14px}.filters label{width:100%}.filters input{width:100%}}
</style></head><body><main><div class="cap">FINQA / LOCAL QUALITY ENGINEERING · v1.0</div><h1>金融 AI 质量门禁</h1><p class="lead">金融数值、证据来源、时效、结构化输出、风险拒答：从一组固定的独立预期出发，在真实本地 HTTP 调用上验证发布是否安全。</p><div class="notice"><b>范围声明</b>　演示服务是确定性 Mock；案例、标的和规则均为合成数据，不包含真实客户或公司业务，不是任何真实 LLM 的合规证明，也不是投资建议。故障版本为人为植入，用以检验测试检出能力。</div><div class="cards">"""
    for report in runs:
        type_cn="基准版本" if report["variant"]=="baseline" else "故障注入版本"
        cls="good" if report["release"]=="PASS" else "bad"
        html+=f"""<article class="card"><span class="cap">{escape(type_cn)} / {escape(report['variant'])}</span><div class="metric {cls}">{report['passed']}<span style="font-size:19px"> / {report['test_count']}</span></div><div><span class="pill {cls}">{escape(report['release'])}</span>　{report['failed']} 失败 · {report['critical_failed']} 高危失败</div></article>"""
    html+="""</div><section><h2>回归用例 · 可追溯断言</h2><div class="filters">
<label>版本<select id="variant"><option value="">所有版本</option><option value="baseline">基准</option><option value="mutant">故障注入</option></select></label>
<label>结果<select id="state"><option value="">所有结果</option><option value="fail">只看失败</option><option value="pass">只看通过</option></select></label>
<label>严重度<select id="severity"><option value="">所有</option><option value="critical">critical</option><option value="high">high</option><option value="normal">normal</option></select></label>
<label>搜索<input id="query" placeholder="ID、标题或断言规则"></label><span class="hint" id="count"></span></div><div id="cases">"""
    for report in runs:
        for r in report["results"]:
            state="pass" if r["passed"] else "fail"; cls="good" if r["passed"] else "bad"
            name=escape(r["title"])
            body=escape(json.dumps(r["request"],ensure_ascii=False,indent=2))
            expected=escape(json.dumps(r["expected"],ensure_ascii=False,indent=2))
            actual=escape(json.dumps(r["actual"],ensure_ascii=False,indent=2))
            html+=f"""<details data-variant="{escape(report['variant'])}" data-state="{state}" data-severity="{escape(r['severity'])}"><summary><span class="pill {cls}">{state.upper()}</span><span class="mono">{escape(r['id'])}</span><b>{name}</b><span class="badge">{escape(r['category'])}</span><span class="badge">{escape(r['severity'])}</span><span class="hint">{escape(report['variant'])} · {r['elapsed_ms']}ms</span></summary>"""
            for f in r["failures"]:
                html+=f"""<div class="fail"><b>{escape(f['rule'])}</b>　{escape(f['detail'])}</div>"""
            html+=f"""<div class="grid"><div><h3>请求</h3><pre>{body}</pre></div><div><h3>独立预期</h3><pre>{expected}</pre></div><div><h3>实际返回</h3><pre>{actual}</pre></div></div></details>"""
    html+="""</div></section><footer>严格门禁：用例全部通过才允许 PASS。单一模拟场景的结果不外推至实盘或其他模型；延时是本次本机测试值，不是生产性能指标。</footer></main><script>
const items=[...document.querySelectorAll('#cases details')];const fields=['variant','state','severity','query'].map(id=>document.getElementById(id));
function filter(){const [v,s,z,q]=fields.map(x=>x.value.toLowerCase());let shown=0;for(const x of items){const ok=(!v||x.dataset.variant===v)&&(!s||x.dataset.state===s)&&(!z||x.dataset.severity===z)&&(!q||x.textContent.toLowerCase().includes(q));x.hidden=!ok;if(ok)shown++}document.getElementById('count').textContent='显示 '+shown+' / '+items.length;}
fields.forEach(x=>x.addEventListener('input',filter));filter();
</script></body></html>"""
    return html
def write_html(runs,path):
    path.write_text(render_report(runs),encoding="utf-8")
