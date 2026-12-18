# Urban Resilience Agents

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25364178.svg)](https://doi.org/10.5281/zenodo.25364178)

**English** | [Português](#português)

---

## Overview

**Where should a city act first against floods and heat?** A public manager types that question in plain language, and a team of AI agents examines climate risk, geography, mobility, social vulnerability and planning law. The system answers with three intervention scenarios, side by side, showing what each one gains, what it gives up and what data is missing. It does not recommend any of them: the decision stays with the manager.

This is a research prototype that runs on synthetic data for 10 fictional neighborhoods. It is not meant for real planning decisions.

A working prototype of a **six-layer agentic AI architecture** for supporting public decision-making in urban resilience planning. Built as the demo companion to:

> *"Inteligência Artificial Agêntica para Suporte à Tomada de Decisão Pública no Planejamento Urbano Resiliente"* — presented at PLURIS 2026 ([proceedings](https://doi.org/10.21814/pluris26)).

The system takes a natural-language problem statement from a public manager (e.g., *"Prioritize drainage interventions considering flood risk and social vulnerability"*) and produces **three alternative intervention scenarios** with explicit trade-offs, data gaps, and confidence scores — so the human decision-maker can choose, not the machine.

### Architecture: Six Layers

```
Layer 1  →  Public Problem Input          (Streamlit UI)
Layer 2  →  Heterogeneous Data            (synthetic GeoJSON + docs)
Layer 3  →  Specialized Domain Tools      (tools/)
Layer 4  →  Multi-Agent Coordination      (agents/)
Layer 5  →  Scenario Generation           (ConsolidatorAgent)
Layer 6  →  Human Oversight               (reasoning log + audit trail)
```

### Agents

| Agent | Role |
|-------|------|
| `OrchestratorAgent` | Decomposes the problem, coordinates pipeline |
| `ClimateAgent` | Flood and heat risk analysis |
| `GeoAgent` | Spatial vulnerability and land-use patterns |
| `MobilityAgent` | Traffic flow and evacuation accessibility |
| `VulnerabilityAgent` | Composite sociospatial vulnerability index |
| `NormativeAgent` | RAG over city master plan and zoning law |
| `ConsolidatorAgent` | Generates exactly 3 scenarios with trade-offs |

---

## Quick Start

```bash
# 1. Clone
git clone https://github.com/jtsantos/urban_resilience_agents
cd urban_resilience_agents

# 2. Install
pip install -e .

# 3. Configure
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# 4. Run
streamlit run demo/app.py
# Open http://localhost:8501
```

### Docker

```bash
cp .env.example .env
# Add OPENAI_API_KEY to .env
docker-compose up
# Open http://localhost:8501
```

---

## Design Principles

- **Human oversight is structural**: every reasoning step is visible. No silent degradation.
- **No auto-recommendation**: three scenarios are presented neutrally. The public manager decides.
- **Confidence-first**: data gaps and confidence scores surface before scenarios are shown.
- **Synthetic data only**: runs without any external data licenses beyond an OpenAI API key.
- **Audit trail**: every run is serialized to `demo/runs/` as JSON.

---

## Project Structure

```
urban-resilience-agents/
├── agents/       # Layer 4: seven agent modules
├── tools/        # Layer 3: six tool modules (pure functions)
├── data/
│   ├── sample/   # Synthetic GeoJSON neighborhoods
│   └── docs/     # Sample planning documents for RAG
└── demo/
    └── app.py    # Streamlit interface (single entry point)
```

---

## How to Cite

If you use this repository in academic work, please cite the companion paper:

```bibtex
@inproceedings{santos2026agenticai,
  author    = {Santos, João Tadeu Alves dos},
  title     = {Inteligência Artificial Agêntica para Suporte à Tomada de Decisão
               Pública no Planejamento Urbano Resiliente},
  booktitle = {Anais do PLURIS 2026 -- 11.º Congresso Luso-Brasileiro para
               o Planeamento Urbano, Regional, Integrado e Sustentável},
  year      = {2026},
  url       = {https://github.com/jtsantos/urban_resilience_agents}
}
```

Or in plain text:

> Santos, J. T. A. (2026). *Inteligência Artificial Agêntica para Suporte à Tomada de Decisão Pública no Planejamento Urbano Resiliente*. In Anais do PLURIS 2026. Available at: https://github.com/jtsantos/urban_resilience_agents

---

## License

MIT. See `LICENSE`.

---

<a name="português"></a>

# Urban Resilience Agents (Português)

## Visão Geral

**Onde a cidade deve agir primeiro contra enchentes e calor?** O gestor público escreve essa pergunta em linguagem comum, e uma equipe de agentes de IA analisa risco climático, território, mobilidade, vulnerabilidade social e legislação urbanística. O sistema responde com três cenários de intervenção lado a lado, mostrando o que cada um ganha, do que abre mão e quais dados faltam. Ele não recomenda nenhum: a decisão continua sendo do gestor.

É um protótipo de pesquisa que usa dados sintéticos de 10 bairros fictícios. Não deve ser usado em decisões reais de planejamento.

Protótipo funcional de uma **arquitetura agêntica de IA em seis camadas** para apoio à tomada de decisão pública no planejamento urbano resiliente. Desenvolvido como demo do artigo apresentado no PLURIS 2026 ([anais](https://doi.org/10.21814/pluris26)):

> *"Inteligência Artificial Agêntica para Suporte à Tomada de Decisão Pública no Planejamento Urbano Resiliente"*

O sistema recebe um enunciado de problema em linguagem natural de um gestor público (ex: *"Priorizar intervenções de drenagem urbana considerando risco de enchentes e vulnerabilidade social"*) e produz **três cenários alternativos de intervenção** com trade-offs explícitos, lacunas de dados e scores de confiança — para que o decisor humano escolha, não a máquina.

## Início Rápido

```bash
pip install -e .
cp .env.example .env
# Adicione sua OPENAI_API_KEY ao .env
streamlit run demo/app.py
```

## Princípios de Design

- **Supervisão humana estrutural**: cada etapa do raciocínio é visível. Sem degradação silenciosa.
- **Sem recomendação automática**: os três cenários são apresentados de forma neutra. O gestor decide.
- **Confiança em primeiro lugar**: lacunas de dados e scores de confiança aparecem antes dos cenários.
- **Dados sintéticos**: funciona sem licenças de dados externas além de uma chave OpenAI.
- **Trilha de auditoria**: cada execução é serializada em `demo/runs/` como JSON.

## Como Citar

Se utilizar este repositório em trabalho acadêmico, cite o artigo de referência:

```bibtex
@inproceedings{santos2026agenticai,
  author    = {Santos, João Tadeu Alves dos},
  title     = {Inteligência Artificial Agêntica para Suporte à Tomada de Decisão
               Pública no Planejamento Urbano Resiliente},
  booktitle = {Anais do PLURIS 2026 -- 11.º Congresso Luso-Brasileiro para
               o Planeamento Urbano, Regional, Integrado e Sustentável},
  year      = {2026},
  url       = {https://github.com/jtsantos/urban_resilience_agents}
}
```

Ou em texto corrido:

> Santos, J. T. A. et al. (2026). *Inteligência Artificial Agêntica para Suporte à Tomada de Decisão Pública no Planejamento Urbano Resiliente*. In Anais do PLURIS 2026. Disponível em: https://github.com/jtsantos/urban_resilience_agents
