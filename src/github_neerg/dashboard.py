"""Public dashboard rendered from the monitor's existing snapshots; no new API calls."""
from __future__ import annotations

import json
from collections import Counter
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape


METRICS = (
    ("Pushes", ("PushEvent",)),
    ("Pull requests", ("PullRequestEvent",)),
    ("Issues", ("IssuesEvent",)),
    ("Revisões", ("PullRequestReviewEvent",)),
    ("Releases", ("ReleaseEvent",)),
)


def read_snapshot(root: Path, period: str, username: str) -> dict | None:
    try:
        snapshot = json.loads((root / "data" / f"{period}-latest.json").read_text(encoding="utf-8"))
        if snapshot["period"] != period or snapshot["username"] != username:
            return None
        date.fromisoformat(snapshot["date"])
        if not isinstance(snapshot["events"], list) or any(
            not isinstance(event, dict) or not isinstance(event.get("type"), str)
            for event in snapshot["events"]
        ):
            return None
        return snapshot
    except (OSError, ValueError, TypeError, KeyError):
        return None


def statistics(snapshot: dict | None) -> tuple[str, ...]:
    if snapshot is None:
        return ("—",) * (len(METRICS) + 1)
    events = snapshot["events"]
    types = Counter(event["type"] for event in events)
    return (str(len(events)), *(str(sum(types[k] for k in keys)) for _, keys in METRICS))


def date_label(snapshot: dict | None) -> str:
    return date.fromisoformat(snapshot["date"]).strftime("%d/%m/%Y") if snapshot else "Sem snapshot"


def render_svg(daily: dict | None, weekly: dict | None) -> str:
    # Only static labels and numeric statistics enter the SVG. No scripts or network calls.
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="840" height="334" viewBox="0 0 840 334" role="img" aria-label="Atividade pública observada no GitHub">',
        '<rect width="840" height="334" rx="16" fill="#0d1117"/>',
        '<g font-family="system-ui,Segoe UI,Arial,sans-serif">',
        '<text x="26" y="36" fill="#f0f6fc" font-size="22" font-weight="700">ANGLUS · ATIVIDADE DE ENGENHARIA</text>',
        '<text x="26" y="59" fill="#9da7b3" font-size="13">Eventos públicos observados · GitHub</text>',
    ]
    for x, title, snap in ((26, "ÚLTIMO RECORTE DIÁRIO · 24h", daily),
                           (432, "ÚLTIMO RECORTE SEMANAL · 7 dias", weekly)):
        total, *values = statistics(snap)
        parts.extend([
            f'<rect x="{x}" y="77" width="382" height="213" rx="12" fill="#161b22" stroke="#30363d"/>',
            f'<text x="{x + 17}" y="104" fill="#79c0ff" font-size="13" font-weight="600">{title}</text>',
            f'<text x="{x + 17}" y="128" fill="#9da7b3" font-size="12">{escape(date_label(snap))}</text>',
            f'<text x="{x + 17}" y="169" fill="#3fb950" font-size="32" font-weight="700">{total}</text>',
            f'<text x="{x + 71}" y="168" fill="#f0f6fc" font-size="13">eventos públicos</text>',
            f'<path d="M{x + 17} 186h348" stroke="#30363d"/>',
        ])
        for i, ((label, _), value) in enumerate(zip(METRICS, values)):
            y = 205 + i * 17
            parts.extend([
                f'<text x="{x + 17}" y="{y}" fill="#c9d1d9" font-size="12">{label}</text>',
                f'<text x="{x + 365}" y="{y}" text-anchor="end" fill="#f0f6fc" font-size="12" font-weight="600">{value}</text>',
            ])
    parts.extend([
        '<text x="26" y="315" fill="#9da7b3" font-size="12">Fonte: snapshots existentes do NEERG. Não mede trabalho local ou privado, nem contribuições do perfil.</text>',
        '</g></svg>',
    ])
    return "\n".join(parts) + "\n"


def render_markdown(daily: dict | None, weekly: dict | None) -> str:
    labels = ("Eventos públicos (total)", *(label for label, _ in METRICS))
    rows = [
        "# Atividade de engenharia | ANGLUS",
        "",
        "[![Portfólio de engenharia ANGLUS](../assets/engineering-portfolio.svg)](../README.md)",
        "",
        "[Explore o portfólio e as soluções](../README.md)",
        "",
        "![Painel de atividade pública](activity-dashboard.svg)",
        "",
        "[![Status da automação (bot)](https://github.com/AnglusBR/github-neerg/actions/workflows/engineering-monitor.yml/badge.svg)](https://github.com/AnglusBR/github-neerg/actions/workflows/engineering-monitor.yml)",
        "",
        "| Indicador | Último recorte diário (24h) | Último recorte semanal (7 dias) |",
        "| :-- | --: | --: |",
        f"| Data do snapshot | {date_label(daily)} | {date_label(weekly)} |",
    ]
    rows.extend(f"| {label} | {d} | {w} |" for label, d, w in zip(labels, statistics(daily), statistics(weekly)))
    rows.extend(["", "## Evidências", ""])
    for period, snapshot, label in (("daily", daily, "Diário"), ("weekly", weekly, "Semanal")):
        if snapshot is not None:
            key = date.fromisoformat(snapshot["date"]).isoformat()
            rows.append(f"- {label}: [snapshot JSON](../data/{period}-latest.json) · [relatório de {date_label(snapshot)}]({period}/{key}.md).")
        else:
            rows.append(f"- {label}: snapshot indisponível.")
    rows.extend([
        "",
        "## Como ler",
        "",
        "- Fonte: API oficial de eventos públicos do GitHub. Os dados correspondem aos dois últimos recortes consultados, com até 100 eventos por consulta e possível atraso de algumas horas.",
        "- Cada push conta como um evento, não como um commit. Os tipos destacados não incluem todos os tipos possíveis; não se deve somar os dois recortes.",
        "- Zero significa que a API não retornou eventos naquele recorte; não significa ausência de desenvolvimento em geral. O traço (—) significa snapshot indisponível.",
        "- Trabalho local, eventos privados e as contribuições do calendário pessoal do GitHub não estão nesta contagem.",
        "- O selo de status representa a execução da automação, não uma contribuição pessoal. Commits de atualização do painel são feitos pelo bot do GitHub Actions.",
        "",
        "[Gráfico pessoal de contribuições no GitHub](https://github.com/AnglusBR) · [Histórico de execução](https://github.com/AnglusBR/github-neerg/actions) · [Relatórios](./)",
        "",
    ])
    return "\n".join(rows)


def write_dashboard(root: Path, username: str) -> None:
    daily = read_snapshot(root, "daily", username)
    weekly = read_snapshot(root, "weekly", username)
    reports = root / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    (reports / "activity-dashboard.svg").write_text(render_svg(daily, weekly), encoding="utf-8")
    (reports / "dashboard.md").write_text(render_markdown(daily, weekly), encoding="utf-8")
