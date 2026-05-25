"""
Camada 1 — Entrada do Problema Público & Camada 6 — Supervisão Humana.

Interface Streamlit do demo de planejamento urbano resiliente.
A UI acessa apenas o Orquestrador — nunca agentes especializados diretamente.
"""

import os
import sys
import random

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# Configuração da página
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Agentes de Resiliência Urbana",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Estilos
# ---------------------------------------------------------------------------

st.markdown("""
<style>
  .scenario-card {
    background-color: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 1rem;
  }
  .confidence-chip {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 12px;
    font-size: 0.78rem;
    font-weight: 600;
    margin-left: 6px;
  }
  .conf-high { background: #d1fae5; color: #065f46; }
  .conf-mid  { background: #fef3c7; color: #92400e; }
  .conf-low  { background: #fee2e2; color: #991b1b; }
  .data-gap-box {
    background: #fff7ed;
    border-left: 4px solid #f97316;
    padding: 0.6rem 0.9rem;
    border-radius: 4px;
    font-size: 0.85rem;
    margin-bottom: 0.4rem;
  }
  .log-entry {
    font-family: monospace;
    font-size: 0.82rem;
    color: #374151;
    padding: 3px 0;
    border-bottom: 1px solid #f1f5f9;
  }
  .log-agent   { color: #1d4ed8; font-weight: 600; }
  .log-tool    { color: #7c3aed; }
  .log-orch    { color: #0f766e; font-weight: 600; }
  .agent-badge {
    display: inline-block;
    padding: 1px 8px;
    border-radius: 10px;
    font-size: 0.72rem;
    font-weight: 600;
    margin-right: 4px;
    background: #e0e7ff;
    color: #3730a3;
  }

  /* ── Impressão ────────────────────────────────────────────── */
  @media print {
    [data-testid="stSidebar"],
    [data-testid="stHeader"],
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"],
    header, footer,
    .stButton,
    .stTextArea,
    [data-testid="stAppViewBlockContainer"] > div:first-child,
    [role="tablist"] { display: none !important; }

    /* Mostra apenas o conteúdo do tab ativo */
    [role="tabpanel"][aria-hidden="true"] { display: none !important; }
    [role="tabpanel"][aria-hidden="false"] { display: block !important; }

    body, [data-testid="stAppViewContainer"] { background: white !important; }
    [data-testid="stMainBlockContainer"] { padding: 0 0.5cm !important; max-width: 100% !important; }
    @page { margin: 1.5cm; size: A4 landscape; }
  }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Sidebar — informações do sistema (enxuta)
# ---------------------------------------------------------------------------

def render_sidebar() -> None:
    with st.sidebar:
        st.markdown("## 🏙️ Resiliência Urbana")
        st.caption("Arquitetura IA Agêntica em Seis Camadas — PLURIS 2026")
        st.markdown("---")
        st.markdown("""
**Agentes ativos:**
- 🌧️ Climático
- 🗺️ Geoespacial
- 🚦 Mobilidade
- 🏘️ Vulnerabilidade
- ⚖️ Normativo
- 🔀 Consolidador
        """)
        st.markdown("---")
        st.caption(
            "Este sistema apoia — mas **não substitui** — "
            "a decisão do gestor público."
        )

# ---------------------------------------------------------------------------
# Gráfico radar
# ---------------------------------------------------------------------------

DIMENSIONS = [
    "climate_risk_reduction",
    "social_equity",
    "mobility_improvement",
    "cost_efficiency",
    "normative_compliance",
]

DIMENSION_LABELS_PT = [
    "Redução de\nRisco Climático",
    "Equidade\nSocial",
    "Melhoria da\nMobilidade",
    "Eficiência\nde Custo",
    "Conformidade\nNormativa",
]

SCENARIO_COLORS = {
    "A": "#ef4444",
    "B": "#3b82f6",
    "C": "#22c55e",
}

# Cores de relatório — paleta mais sóbria para impressão
REPORT_COLORS = {
    "A": "#1e3a5f",   # azul-marinho escuro
    "B": "#1a6fa8",   # azul médio
    "C": "#0d9488",   # verde-azulado
}

DIMENSION_LABELS_DISPLAY = {
    "climate_risk_reduction": "Redução de Risco Climático",
    "social_equity":          "Equidade Social",
    "mobility_improvement":   "Melhoria da Mobilidade",
    "cost_efficiency":        "Eficiência de Custo",
    "normative_compliance":   "Conformidade Normativa",
}


def build_radar(scenarios: list[dict]) -> go.Figure:
    fig = go.Figure()
    for scenario in scenarios:
        label = scenario.get("label", "?")
        indicators = scenario.get("indicators", {})
        values = [indicators.get(d, 0.0) for d in DIMENSIONS]
        values_c = values + [values[0]]
        labels_c = DIMENSION_LABELS_PT + [DIMENSION_LABELS_PT[0]]
        title = scenario.get("title", "")
        fig.add_trace(go.Scatterpolar(
            r=values_c,
            theta=labels_c,
            fill="toself",
            name=f"Cenário {label}: {title}",
            line_color=SCENARIO_COLORS.get(label, "#6b7280"),
            fillcolor=SCENARIO_COLORS.get(label, "#6b7280"),
            opacity=0.22,
        ))
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 1], tickfont_size=9),
            angularaxis=dict(tickfont_size=10),
        ),
        showlegend=True,
        legend=dict(orientation="h", y=-0.18, font_size=11),
        margin=dict(t=20, b=90, l=70, r=70),
        height=430,
    )
    return fig

# ---------------------------------------------------------------------------
# Card de cenário
# ---------------------------------------------------------------------------

def render_scenario_card(scenario: dict) -> None:
    label      = scenario.get("label", "?")
    title      = scenario.get("title", "")
    just       = scenario.get("justification", "")
    trade_offs = scenario.get("trade_offs", "")
    alerts     = scenario.get("normative_alerts", [])
    indicators = scenario.get("indicators", {})
    total_cost = scenario.get("total_estimated_cost_brl", 0)
    population = scenario.get("total_population_benefited", 0)
    confidence = scenario.get("confidence", 0.0)
    bairros    = scenario.get("neighborhood_ids", [])

    conf_class = "conf-high" if confidence >= 0.75 else "conf-mid" if confidence >= 0.55 else "conf-low"
    color = SCENARIO_COLORS.get(label, "#6b7280")

    st.markdown(
        f'<div style="border-top:4px solid {color};padding:6px 0 2px 0;">'
        f'<span style="color:{color};font-size:1.15rem;font-weight:700;">Cenário {label}</span>'
        f'&nbsp;&nbsp;<span style="color:#374151;font-size:1rem;">{title}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )
    st.markdown("")

    col_left, col_right = st.columns([3, 2])

    with col_left:
        st.markdown("**Justificativa**")
        st.write(just)

        if trade_offs:
            st.markdown("**Concessões (trade-offs)**")
            st.info(trade_offs)

        if alerts:
            st.markdown("**⚖️ Alertas Normativos**")
            for alert in alerts:
                st.warning(alert)

    with col_right:
        st.markdown("**Métricas principais**")
        m1, m2 = st.columns(2)
        m1.metric("Custo estimado", f"R$ {total_cost:,.0f}")
        m2.metric("Pop. beneficiada", f"{population:,}")

        if confidence:
            st.markdown(
                f'Confiança: <span class="confidence-chip {conf_class}">{confidence:.0%}</span>',
                unsafe_allow_html=True,
            )

        st.markdown("**Indicadores**")
        for dim in DIMENSIONS:
            val = indicators.get(dim, 0.0)
            label_text = DIMENSION_LABELS_DISPLAY[dim]
            st.markdown(
                f'<div style="font-size:0.78rem;margin-top:5px;">{label_text}: {val:.2f}</div>'
                f'<div style="background:#e5e7eb;border-radius:4px;height:7px;">'
                f'<div style="width:{val*100:.0f}%;background:{color};height:7px;border-radius:4px;"></div>'
                f'</div>',
                unsafe_allow_html=True,
            )

        if bairros:
            st.markdown("**Bairros-alvo**")
            st.caption(", ".join(bairros))

# ---------------------------------------------------------------------------
# Aba de rastreabilidade
# ---------------------------------------------------------------------------

_AGENT_COLORS = {
    "Orchestrator":        ("log-orch",  "🔀"),
    "ClimateAgent":        ("log-agent", "🌧️"),
    "GeoAgent":            ("log-agent", "🗺️"),
    "MobilityAgent":       ("log-agent", "🚦"),
    "VulnerabilityAgent":  ("log-agent", "🏘️"),
    "NormativeAgent":      ("log-agent", "⚖️"),
    "ConsolidatorAgent":   ("log-agent", "🔀"),
}

def _format_log_entry(entry: str) -> str:
    for agent, (css, emoji) in _AGENT_COLORS.items():
        if entry.startswith(agent):
            rest = entry[len(agent):]
            return (
                f'<div class="log-entry">'
                f'<span class="{css}">{emoji} {agent}</span>{rest}'
                f'</div>'
            )
    return f'<div class="log-entry">▸ {entry}</div>'


def render_rastreabilidade(ctx: dict) -> None:
    log   = ctx.get("reasoning_log", [])
    gaps  = ctx.get("data_gaps", [])
    scores = ctx.get("confidence_scores", {})

    # --- Scores de confiança ---
    st.markdown("### Confiança por agente")
    st.caption("Valores abaixo de 55% indicam análise com dados insuficientes.")

    if scores:
        cols = st.columns(len(scores))
        for col, (agent, score) in zip(cols, scores.items()):
            label_map = {
                "climate": "Climático",
                "geo": "Geoespacial",
                "mobility": "Mobilidade",
                "vulnerability": "Vulnerabilidade",
                "normative": "Normativo",
                "consolidator": "Consolidador",
            }
            color = "normal" if score >= 0.75 else "off"
            col.metric(
                label=label_map.get(agent, agent.capitalize()),
                value=f"{score:.0%}",
                delta="✓ adequado" if score >= 0.75 else "⚠ baixo",
                delta_color=color,
            )
    else:
        st.info("Execute uma análise para ver os scores de confiança.")

    st.markdown("---")

    # --- Lacunas de dados ---
    if gaps:
        st.markdown(f"### ⚠️ Lacunas de dados identificadas ({len(gaps)})")
        st.caption(
            "O sistema identificou as seguintes limitações nos dados antes de gerar os cenários. "
            "Considere-as ao tomar a decisão."
        )
        for gap in gaps:
            st.markdown(f'<div class="data-gap-box">{gap}</div>', unsafe_allow_html=True)
        st.markdown("")

    st.markdown("---")

    # --- Log de raciocínio ---
    st.markdown(f"### 🔍 Registro de raciocínio dos agentes ({len(log)} passos)")
    st.caption(
        "Cada linha representa um passo executado por um agente ou uma chamada de ferramenta. "
        "Este registro garante a rastreabilidade completa da análise."
    )

    if log:
        log_html = "".join(_format_log_entry(e) for e in log)
        st.markdown(
            f'<div style="background:#f8fafc;border:1px solid #e2e8f0;'
            f'border-radius:6px;padding:12px 16px;max-height:480px;overflow-y:auto;">'
            f'{log_html}'
            f'</div>',
            unsafe_allow_html=True,
        )
    else:
        st.info("Nenhum registro disponível ainda.")

    st.markdown("---")
    st.caption("Trilha de auditoria completa salva em `demo/runs/` ao final de cada execução.")

# ---------------------------------------------------------------------------
# Aba de relatório — visualização para impressão
# ---------------------------------------------------------------------------

def build_report_bars(scenarios: list[dict]) -> go.Figure:
    """
    Figura com 3 gráficos de barras horizontais empilhados (um por cenário).
    Dimensionada para impressão A4.
    """
    titles = [
        f"Cenário {s.get('label','?')} — {s.get('title','')}"
        for s in scenarios
    ]
    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        subplot_titles=titles,
        vertical_spacing=0.10,
    )

    labels_pt = [DIMENSION_LABELS_DISPLAY[d] for d in DIMENSIONS]

    for i, scenario in enumerate(scenarios, start=1):
        label  = scenario.get("label", "?")
        color  = REPORT_COLORS.get(label, "#374151")
        values = [scenario.get("indicators", {}).get(d, 0.0) for d in DIMENSIONS]

        fig.add_trace(
            go.Bar(
                x=values,
                y=labels_pt,
                orientation="h",
                marker_color=color,
                marker_opacity=0.88,
                text=[f"{v:.2f}" for v in values],
                textposition="outside",
                textfont=dict(size=10),
                showlegend=False,
            ),
            row=i, col=1,
        )

    # Título dos subplots em negrito e colorido
    for i, (annotation, scenario) in enumerate(zip(fig.layout.annotations, scenarios)):
        annotation.update(
            font=dict(size=11, color=REPORT_COLORS.get(scenario.get("label", "?"), "#1f2937")),
            x=0, xanchor="left",
        )

    fig.update_xaxes(range=[0, 1.18], showticklabels=False, showgrid=False, zeroline=False)
    fig.update_yaxes(tickfont=dict(size=10), automargin=True)
    fig.update_layout(
        height=440,
        margin=dict(l=0, r=55, t=28, b=5),
        plot_bgcolor="white",
        paper_bgcolor="white",
    )
    return fig


def build_report_radar(scenarios: list[dict]) -> go.Figure:
    """Versão do radar com cores de relatório (paleta sóbria)."""
    fig = go.Figure()
    for scenario in scenarios:
        label = scenario.get("label", "?")
        color = REPORT_COLORS.get(label, "#374151")
        indicators = scenario.get("indicators", {})
        values = [indicators.get(d, 0.0) for d in DIMENSIONS]
        values_c = values + [values[0]]
        labels_c = DIMENSION_LABELS_PT + [DIMENSION_LABELS_PT[0]]
        fig.add_trace(go.Scatterpolar(
            r=values_c,
            theta=labels_c,
            fill="toself",
            name=f"Cenário {label}",
            line_color=color,
            fillcolor=color,
            opacity=0.18,
            line_width=2,
        ))
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 1], tickfont_size=9),
            angularaxis=dict(tickfont_size=11),
        ),
        showlegend=True,
        legend=dict(orientation="v", x=0, y=-0.18, font_size=11),
        margin=dict(t=20, b=90, l=50, r=50),
        height=440,
        paper_bgcolor="white",
        plot_bgcolor="white",
    )
    return fig


def render_relatorio(ctx: dict) -> None:
    """Visualização compacta para impressão / exportação para relatório."""
    scenarios = ctx.get("scenarios", [])
    if not scenarios:
        st.info("Execute uma análise para gerar o relatório.")
        return

    problem = ctx.get("problem_statement", "")

    # Cabeçalho do relatório
    st.markdown(
        f"""
        <div style="border-bottom:2px solid #1e3a5f;padding-bottom:8px;margin-bottom:16px;">
          <div style="font-size:0.8rem;color:#6b7280;text-transform:uppercase;letter-spacing:1px;">
            Relatório de Apoio à Decisão — Resiliência Urbana
          </div>
          <div style="font-size:1.05rem;font-weight:600;color:#1e3a5f;margin-top:2px;">
            {problem}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Botão de impressão via JavaScript
    st.markdown(
        """
        <a href="javascript:window.print()"
           style="display:inline-block;padding:6px 18px;background:#1e3a5f;color:white;
                  border-radius:6px;font-size:0.85rem;font-weight:600;text-decoration:none;
                  margin-bottom:18px;">
          🖨️ Imprimir / Exportar PDF
        </a>
        <span style="font-size:0.78rem;color:#6b7280;margin-left:10px;">
          Use Ctrl+P · recomendado: orientação paisagem
        </span>
        """,
        unsafe_allow_html=True,
    )

    # Layout principal: barras à esquerda, radar à direita
    col_bars, col_radar = st.columns([11, 9], gap="large")

    with col_bars:
        st.markdown(
            '<div style="font-size:0.72rem;color:#6b7280;text-transform:uppercase;'
            'letter-spacing:0.8px;margin-bottom:4px;">Seção esquerda — indicadores por cenário</div>',
            unsafe_allow_html=True,
        )
        st.plotly_chart(build_report_bars(scenarios), use_container_width=True)

        # Nota de compensações abaixo de cada cenário
        for scenario in scenarios:
            label  = scenario.get("label", "?")
            color  = REPORT_COLORS.get(label, "#374151")
            trade  = scenario.get("trade_offs", "")
            if trade:
                st.markdown(
                    f'<div style="font-size:0.76rem;color:{color};font-style:italic;'
                    f'margin-bottom:4px;">*Compensações (Cenário {label}): {trade}</div>',
                    unsafe_allow_html=True,
                )

    with col_radar:
        st.markdown(
            '<div style="font-size:0.72rem;color:#6b7280;text-transform:uppercase;'
            'letter-spacing:0.8px;margin-bottom:4px;">Seção direita — visão comparativa</div>',
            unsafe_allow_html=True,
        )
        st.plotly_chart(build_report_radar(scenarios), use_container_width=True)

        # Legenda de cores
        for scenario in scenarios:
            label = scenario.get("label", "?")
            title = scenario.get("title", "")
            color = REPORT_COLORS.get(label, "#374151")
            st.markdown(
                f'<div style="font-size:0.82rem;margin-bottom:2px;">'
                f'<span style="display:inline-block;width:14px;height:14px;'
                f'background:{color};border-radius:3px;vertical-align:middle;margin-right:6px;"></span>'
                f'<strong>Cenário {label}</strong> — {title}</div>',
                unsafe_allow_html=True,
            )

    # Rodapé
    st.markdown(
        '<div style="border-top:1px solid #e2e8f0;margin-top:18px;padding-top:8px;'
        'font-size:0.76rem;color:#6b7280;text-align:right;">'
        '*Decisão final: gestor público &nbsp;|&nbsp; '
        'Gerado por Agentes de Resiliência Urbana · PLURIS 2026'
        '</div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Exemplos de problemas
# ---------------------------------------------------------------------------

EXEMPLOS = [
    "Priorizar intervenções de drenagem urbana considerando risco de enchentes e vulnerabilidade social",
    "Identificar bairros para melhoria das rotas de evacuação de emergência antes da temporada de chuvas",
    "Elaborar plano custo-efetivo para redução do efeito de ilha de calor em áreas de baixa renda",
    "Priorizar infraestrutura de drenagem urbana para o próximo ciclo orçamentário municipal",
]

# ---------------------------------------------------------------------------
# Aplicação principal
# ---------------------------------------------------------------------------

def main() -> None:
    render_sidebar()

    st.title("🏙️ Agentes de Resiliência Urbana")
    st.caption(
        "Arquitetura de IA agêntica em seis camadas para apoio à tomada de decisão pública no "
        "planejamento urbano resiliente · Demo do artigo PLURIS 2026"
    )

    if not os.environ.get("OPENAI_API_KEY"):
        st.error(
            "⚠️ **OPENAI_API_KEY não encontrada.** "
            "Copie `.env.example` para `.env`, adicione sua chave e reinicie o Streamlit."
        )
        st.stop()

    if "shared_context" not in st.session_state:
        st.session_state.shared_context = None
    if "running" not in st.session_state:
        st.session_state.running = False

    # ------------------------------------------------------------------
    # Painel de entrada
    # ------------------------------------------------------------------
    st.markdown("### 📝 Enunciado do Problema")
    st.caption(
        "Descreva o desafio de resiliência urbana em linguagem natural. "
        "O sistema ativará todos os agentes especializados e gerará três cenários de intervenção."
    )

    col_input, col_sample = st.columns([3, 1])
    with col_sample:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🎲 Carregar exemplo", use_container_width=True):
            st.session_state["sample_problem"] = random.choice(EXEMPLOS)

    with col_input:
        problem = st.text_area(
            "Enunciado",
            value=st.session_state.get("sample_problem", EXEMPLOS[0]),
            height=100,
            label_visibility="collapsed",
            placeholder="Descreva o problema público em linguagem natural...",
        )

    run_btn = st.button(
        "🚀 Executar Análise",
        type="primary",
        disabled=st.session_state.running,
    )

    # ------------------------------------------------------------------
    # Execução do pipeline
    # ------------------------------------------------------------------
    if run_btn and problem.strip():
        st.session_state.running = True
        st.session_state.shared_context = None

        with st.spinner("Executando pipeline multiagente… aguarde 30–90 segundos."):
            barra = st.progress(0, text="Inicializando Orquestrador...")
            from agents.orchestrator import Orchestrator
            orch = Orchestrator()
            try:
                barra.progress(10, text="Orquestrador decompondo o problema...")
                result = orch.run(problem.strip())
                barra.progress(100, text="Pipeline concluído.")
                st.session_state.shared_context = result
            except Exception as exc:
                st.error(f"Erro no pipeline: {exc}")
                st.session_state.running = False
                st.stop()

        st.session_state.running = False
        st.rerun()

    # ------------------------------------------------------------------
    # Painel de resultados
    # ------------------------------------------------------------------
    ctx = st.session_state.shared_context

    if ctx is None:
        st.markdown("---")
        st.info(
            "Insira um enunciado e clique em **Executar Análise** para iniciar o pipeline. "
            "O registro de raciocínio ficará disponível na aba **Rastreabilidade** ao final."
        )
        return

    scenarios = ctx.get("scenarios", [])
    if not scenarios:
        st.warning(
            "Nenhum cenário foi gerado. Verifique a aba **Rastreabilidade** para detalhes."
        )

    st.markdown("---")

    # Abas principais de resultados
    tab_cenarios, tab_rastr, tab_rel = st.tabs(["📊 Cenários", "🔍 Rastreabilidade", "📄 Relatório"])

    # ── Aba Cenários ──────────────────────────────────────────────────
    with tab_cenarios:
        if not scenarios:
            st.info("Nenhum cenário disponível.")
        else:
            # Alerta de lacunas de dados
            gaps = ctx.get("data_gaps", [])
            if gaps:
                with st.expander(
                    f"⚠️ {len(gaps)} lacuna(s) de dados identificada(s) — revise antes de decidir",
                    expanded=False,
                ):
                    for gap in gaps:
                        st.markdown(f'<div class="data-gap-box">{gap}</div>', unsafe_allow_html=True)

            # Gráfico radar
            st.markdown("#### Comparação dos Cenários — Cinco Dimensões")
            st.caption(
                "Valores mais altos são melhores em todos os eixos. "
                "**Nenhum cenário é recomendado** — a escolha é do gestor público."
            )
            if len(scenarios) >= 2:
                st.plotly_chart(build_radar(scenarios), use_container_width=True)

            # Cards de cenário
            st.markdown("#### Os Três Cenários de Intervenção")
            st.caption(
                "Cada cenário otimiza um objetivo diferente. "
                "As concessões são explicitadas para que o decisor possa ponderá-las."
            )
            tabs_sc = st.tabs([
                f"Cenário {s.get('label', i+1)}" for i, s in enumerate(scenarios)
            ])
            for tab_sc, scenario in zip(tabs_sc, scenarios):
                with tab_sc:
                    render_scenario_card(scenario)

            # Síntese cruzada
            cross_synth = ctx.get("cross_scenario_synthesis", "")
            if cross_synth:
                st.markdown("#### Síntese comparativa")
                st.write(cross_synth)

            st.markdown("---")
            st.caption(
                "**Nota de apoio à decisão:** Este sistema apresenta opções analíticas — não decide. "
                "O gestor público é o responsável pela escolha final do investimento."
            )

    # ── Aba Rastreabilidade ───────────────────────────────────────────
    with tab_rastr:
        render_rastreabilidade(ctx)

    # ── Aba Relatório ─────────────────────────────────────────────────
    with tab_rel:
        render_relatorio(ctx)


if __name__ == "__main__":
    main()
