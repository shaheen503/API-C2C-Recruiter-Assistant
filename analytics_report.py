"""Generate a self-contained dark HTML analytics report from reviewed job data."""
from __future__ import annotations

from datetime import datetime, timezone
from html import escape

import pandas as pd


def build_analytics_html(jobs: pd.DataFrame) -> str:
    data = jobs.copy()
    total = len(data)
    contacts = (
        data.get("recruiter_email", pd.Series(dtype=str))
        .fillna("").astype(str).str.strip().ne("").sum()
    )
    companies = (
        data["company"].fillna("Unknown").astype(str).value_counts().head(10)
        if "company" in data else pd.Series(dtype=int)
    )
    keywords = (
        data["keyword"].fillna("Unknown").astype(str).value_counts().head(10)
        if "keyword" in data else pd.Series(dtype=int)
    )

    columns = [
        c for c in [
            "job_title", "company", "location", "posted_at",
            "recruiter_name", "recruiter_email", "post_url"
        ] if c in data.columns
    ]
    table_rows = []
    for _, row in data[columns].head(250).iterrows():
        cells = []
        for col in columns:
            value = "" if pd.isna(row[col]) else str(row[col])
            if col == "post_url" and value.startswith(("https://", "http://")):
                safe_url = escape(value, quote=True)
                cells.append(f'<td><a href="{safe_url}" target="_blank" rel="noopener">Open post</a></td>')
            else:
                cells.append(f"<td>{escape(value)}</td>")
        table_rows.append("<tr>" + "".join(cells) + "</tr>")

    def list_items(series: pd.Series) -> str:
        if series.empty:
            return "<li>No data</li>"
        return "".join(
            f"<li><span>{escape(str(label))}</span><b>{int(count)}</b></li>"
            for label, count in series.items()
        )

    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    header_cells = "".join(f"<th>{escape(c.replace('_', ' ').title())}</th>" for c in columns)
    body = "".join(table_rows) or f'<tr><td colspan="{max(1, len(columns))}">No matching jobs</td></tr>'

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Recruiter Assistant - Analytics</title>
<style>
:root{{color-scheme:dark}}*{{box-sizing:border-box}}body{{margin:0;background:#0b1220;color:#e5e7eb;font:15px/1.5 Arial,sans-serif}}
main{{max-width:1200px;margin:36px auto;padding:0 20px}}h1{{font-size:30px;margin-bottom:4px}}.muted{{color:#94a3b8}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:14px;margin:24px 0}}
.card,section{{background:#111c2e;border:1px solid #26364d;border-radius:14px;padding:18px}}
.metric{{font-size:30px;font-weight:700;color:#7dd3fc}}.columns{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}
ul{{list-style:none;padding:0;margin:0}}li{{display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid #26364d}}
.table-wrap{{overflow:auto;margin-top:14px}}table{{border-collapse:collapse;width:100%;font-size:13px}}th,td{{text-align:left;padding:10px;border-bottom:1px solid #26364d;white-space:nowrap}}th{{color:#7dd3fc}}
a{{color:#7dd3fc}}@media(max-width:700px){{.columns{{grid-template-columns:1fr}}}}
</style></head><body><main>
<h1>Recruiter Assistant Analytics</h1><div class="muted">Generated {generated} · Review all contacts before outreach.</div>
<div class="cards">
<div class="card"><div class="muted">Job posts</div><div class="metric">{total}</div></div>
<div class="card"><div class="muted">Recruiter email fields</div><div class="metric">{int(contacts)}</div></div>
<div class="card"><div class="muted">Unique companies</div><div class="metric">{int(data['company'].nunique()) if 'company' in data else 0}</div></div>
</div>
<div class="columns">
<section><h2>Keyword distribution</h2><ul>{list_items(keywords)}</ul></section>
<section><h2>Top companies</h2><ul>{list_items(companies)}</ul></section>
</div>
<section style="margin-top:14px"><h2>Reviewed job records</h2>
<div class="table-wrap"><table><thead><tr>{header_cells}</tr></thead><tbody>{body}</tbody></table></div>
<p class="muted">Report includes up to 250 rows. It is generated locally from the current dashboard dataset.</p>
</section></main></body></html>"""
