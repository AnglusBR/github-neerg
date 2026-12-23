# GitHub Neerg

Monitor de engenharia que transforma eventos públicos reais do GitHub em relatórios diários e semanais verificáveis.

## Atividade de engenharia | ANGLUS

[![Painel de atividade pública: últimos recortes diário e semanal](reports/activity-dashboard.svg)](reports/dashboard.md)

[![Status da automação (bot)](https://github.com/AnglusBR/github-neerg/actions/workflows/engineering-monitor.yml/badge.svg)](https://github.com/AnglusBR/github-neerg/actions/workflows/engineering-monitor.yml)

**[Abrir painel completo, fontes e datas →](reports/dashboard.md)** · [Gráfico pessoal de contribuições no GitHub](https://github.com/AnglusBR)

O painel usa apenas os snapshots públicos do monitor e não representa o calendário de contribuições pessoais. Se a API não retornar eventos, mostra zero; isso não mede trabalho local ou privado. A execução do bot tem seu próprio status.

## O que ele faz

- coleta eventos públicos recentes de um usuário usando a API oficial do GitHub;
- resume pushes, pull requests, issues, revisões e releases por repositório;
- executa testes antes de publicar qualquer relatório;
- usa GitHub Models, quando disponível, para sugerir próximos passos técnicos;
- grava uma nova versão somente quando os dados de entrada realmente mudam;
- identifica toda alteração automática como `github-actions[bot]`.

O projeto não cria commits vazios, não falsifica autoria e não inventa atividade. A API de eventos pode apresentar atraso de até algumas horas, portanto os relatórios são atualizados várias vezes ao dia e permanecem idempotentes quando não há eventos novos.

## Execução local

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
python -m github_neerg.cli --username AnglusBR --period daily --output .
```

Para habilitar a análise por IA fora do GitHub Actions:

```bash
python -m github_neerg.cli \
  --username AnglusBR \
  --period daily \
  --output . \
  --ai-token "$GITHUB_TOKEN"
```

## Automação

O workflow `engineering-monitor.yml` roda cinco vezes por dia, todos os dias. Aos domingos também produz um relatório semanal. Relatórios, snapshots e painel só são enviados quando o conteúdo mudou. O painel usa os mesmos dados e a mesma execução, sem outro workflow ou consulta à API.

Os commits automáticos usam a identidade oficial do bot do GitHub e não são apresentados como trabalho manual do proprietário.

