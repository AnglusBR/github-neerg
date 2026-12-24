<p align="center">
  <img src="assets/engineering-portfolio.svg" alt="Michael Anglus · Engineering Portfolio" width="100%" />
</p>

<p align="center">
  <strong>Founder da Anglus Software · Engenharia de produtos digitais</strong><br />
  Construção de plataformas que conectam tecnologia a operações reais.
</p>

<p align="center">
  <a href="https://github.com/AnglusBR">GitHub & Contribuições</a> •
  <a href="https://github.com/AnglusBR/michel-anglus">Portfólio técnico</a> •
  <a href="https://anglus.com.br">Anglus Software</a> •
  <a href="reports/dashboard.md">Painel de atividade</a>
</p>

## Ecossistema em foco

| Produto / projeto | O que resolve | Explore |
| :-- | :-- | :-- |
| **ChatNic** | Plataforma de atendimento, automação e gestão de conversas. | [Site comercial](https://chatnic.com.br) |
| **GPS Safe** | Rastreamento de veículos, telemetria, gestão de frotas, alertas e relatórios. | [Plataforma](https://gpssafe.com.br) |
| **GPS Safe — Embarque** | Controle corporativo de embarques, QR Code, RFID e registros operacionais. | [Embarque corporativo](https://bus.gpssafe.com.br) · [Descrição pública](https://gpssafe.com.br/) |
| **NEERG** | Monitor público de engenharia: coleta via API, testes, relatórios automatizados e atualização determinística. | [Código](src/github_neerg) · [Histórico CI](https://github.com/AnglusBR/github-neerg/actions) |

## Áreas de atuação

**Produto digital** · SaaS, e-commerce, atendimento e automação  
**Engenharia** · arquitetura, APIs, backend, frontend e mobile  
**Infraestrutura** · cloud, Linux, containers, integração e operação  
**Sistemas conectados** · telemetria, geolocalização, hardware e segurança

Essas áreas são apresentadas no [portfólio público de Michael Anglus](https://github.com/AnglusBR/michel-anglus). As soluções listadas acima têm páginas públicas; as métricas abaixo são observações da API pública do GitHub, não uma medida de toda a operação.

---

# Engineering Activity | NEERG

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
- atualiza os relatórios de eventos quando os dados de entrada mudam;
- registra cada execução concluída do monitor, com resultado dos testes e link verificável do GitHub Actions em `reports/runs/`.

O projeto registra atividade observada e execuções automatizadas reais, sem criar eventos ou commits vazios. A API de eventos pode apresentar atraso de até algumas horas; os relatórios de eventos permanecem idempotentes quando não há dados novos, independentemente do registro operacional das execuções.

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

O workflow `engineering-monitor.yml` faz cinco coletas completas por dia, todos os dias, e um relatório semanal aos domingos. Além disso, roda três verificações automatizadas de testes por dia útil e sete por sábado ou domingo, sem chamada adicional de IA. São oito execuções ao dia de segunda a sexta, doze aos sábados e domingos, mais a revisão semanal do domingo. Relatórios, snapshots e painel são atualizados quando o conteúdo muda. Cada execução bem-sucedida também gera um registro operacional único, com o identificador da execução, competência diária/semanal, commit de origem e link para os testes. As verificações adicionais executam os testes reais e registram seu resultado, sem coletar novamente os eventos e sem chamar o serviço de IA. Não há outro workflow.

Os commits das execuções são delegados pela conta AnglusBR e identificados como `AnglusBR (NEERG automation)`, com `github-actions[bot]` como committer. Eles registram trabalho automatizado do projeto, não trabalho manual do proprietário. A intensidade do calendário de contribuições é definida pelo GitHub.

