from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import pydeck as pdk
import streamlit as st

from app.components import callout, footer, hero, metric_card, section_title, signal_card, topbar
from app.data_access import DataAccess
from app.mock_data import TIMELINE
from app.styles import global_css


st.set_page_config(
    page_title="BiotaFlux · Biodiversity Change Intelligence",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(global_css(), unsafe_allow_html=True)

DATA = DataAccess()


def sidebar() -> str:
    with st.sidebar:
        st.markdown("### ◌ BIOTAFLUX")
        st.caption("Biodiversity Change Intelligence")
        st.markdown("---")
        page = st.radio(
            "Navigate",
            [
                "Observatory",
                "Range Shift Explorer",
                "Species Intelligence",
                "Investigation Lab",
                "Agent Console",
                "Pipeline & Trust",
            ],
            label_visibility="collapsed",
        )
        st.markdown("---")
        st.caption("DATA STATUS")
        st.markdown(
            f"**{'● LIVE LAKEBASE' if DATA.mode == 'LIVE' else '● DEMO FALLBACK'}**"
        )
        st.caption(
            "The demo fallback exists so reviewers can inspect the complete UI before Lakebase is configured. "
            "It is visibly labelled and must not be presented as live evidence."
        )
        st.markdown("---")
        st.caption("SCIENTIFIC GUARDRAIL")
        st.caption("A surprise signal is an observation anomaly — not proof of range expansion, invasion, or climate causation.")
        return page


def map_layers(df: pd.DataFrame):
    if df.empty:
        return []
    rows = df.copy()
    rows["color"] = rows["severity"].map({
        "exceptional": [255, 125, 142, 220],
        "high": [255, 201, 107, 220],
        "emerging": [87, 215, 232, 220],
        "watch": [182, 243, 107, 210],
    }).apply(lambda x: x if isinstance(x, list) else [182, 243, 107, 200])
    scatter = pdk.Layer(
        "ScatterplotLayer",
        data=rows,
        get_position="[recent_longitude, recent_latitude]",
        get_fill_color="color",
        get_line_color=[238, 255, 246, 160],
        get_radius="80000 + surprise_score * 900",
        radius_min_pixels=5,
        radius_max_pixels=24,
        line_width_min_pixels=1,
        stroked=True,
        pickable=True,
        auto_highlight=True,
    )
    arcs = pdk.Layer(
        "ArcLayer",
        data=rows,
        get_source_position="[baseline_longitude, baseline_latitude]",
        get_target_position="[recent_longitude, recent_latitude]",
        get_source_color=[84, 230, 176, 65],
        get_target_color="color",
        get_width="2 + surprise_score / 35",
        width_min_pixels=1,
        pickable=True,
    )
    return [arcs, scatter]


def render_map(df: pd.DataFrame, height: int = 500):
    view = pdk.ViewState(latitude=48.5, longitude=7.0, zoom=3.05, pitch=29, bearing=-3)
    deck = pdk.Deck(
        layers=map_layers(df),
        initial_view_state=view,
        map_style="https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json",
        tooltip={
            "html": "<b>{common_name}</b><br/><i>{scientific_name}</i><br/>Surprise: <b>{surprise_score}</b><br/>{distance_km} km from baseline centroid",
            "style": {"backgroundColor": "#0b1d17", "color": "#f1fff6", "border": "1px solid #315246"},
        },
    )
    st.pydeck_chart(deck, use_container_width=True, height=height)


def observatory():
    hero()
    signals = DATA.signals()
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Emerging signals", str(len(signals)), "ranked by observation surprise", True)
    with c2:
        high = int((signals["surprise_score"] >= 65).sum()) if not signals.empty else 0
        metric_card("High priority", str(high), "score ≥ 65 · review recommended")
    with c3:
        records = int(signals["recent_count"].sum() + signals["baseline_count"].sum()) if not signals.empty else 0
        metric_card("Evidence records", f"{records:,}", "baseline + recent evidence")
    with c4:
        inv = DATA.investigations()
        metric_card("Open investigations", str(len(inv)), "human + agent review queue")

    st.write("")
    left, right = st.columns([1.8, 1], gap="large")
    with left:
        section_title("Living Frontier", "Observed recent locations linked to historical baseline centroids")
        render_map(signals, 520)
    with right:
        section_title("Priority Signals", "What deserves attention first")
        for _, row in signals.head(4).iterrows():
            signal_card(row.to_dict())

    st.write("")
    c1, c2 = st.columns([1.25, 1], gap="large")
    with c1:
        section_title("Signal Distribution", "A portfolio view of observational surprise")
        fig = px.bar(
            signals.sort_values("surprise_score"),
            x="surprise_score",
            y="common_name",
            orientation="h",
            text="surprise_score",
            labels={"surprise_score": "Surprise score", "common_name": "Species"},
        )
        fig.update_traces(marker_color="#82e7aa", textposition="outside", textfont_color="#cfe6da")
        fig.update_layout(
            height=350,
            margin=dict(l=0, r=35, t=10, b=0),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#9db8ab", xaxis=dict(gridcolor="rgba(168,255,207,.08)", range=[0,100]),
            yaxis=dict(title=""),
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    with c2:
        section_title("Evidence Discipline", "BiotaFlux is designed to be useful without overstating what the data proves")
        callout("<strong>Observed:</strong> records, coordinates, dates, counts and source metadata are evidence. <strong>Derived:</strong> distance, novelty and Surprise Score are transparent deterministic features. <strong>Not inferred:</strong> causality, population abundance or invasive status without external evidence.")
        st.write("")
        callout("Sampling effort varies by country, platform and year. Absence of GBIF observations is <strong>not</strong> treated as species absence. Every high-priority signal is routed to investigation rather than automatically declared a biological range shift.", warning=True)


def explorer():
    topbar(DATA.mode)
    st.markdown("## Range Shift Explorer")
    st.caption("Filter, inspect and compare anomalous occurrence signals across the living landscape.")
    signals = DATA.signals()
    f1, f2, f3 = st.columns([1, 1, 1.2])
    with f1:
        min_score = st.slider("Minimum surprise", 0, 100, 45, 5)
    with f2:
        severities = st.multiselect("Severity", ["exceptional", "high", "emerging", "watch"], default=["exceptional", "high", "emerging"])
    with f3:
        query = st.text_input("Species search", placeholder="e.g. bee-eater, Merops, spider…")

    view = signals[signals["surprise_score"] >= min_score].copy()
    if severities:
        view = view[view["severity"].isin(severities)]
    if query:
        q = query.lower()
        view = view[view.apply(lambda r: q in str(r.get("common_name", "")).lower() or q in str(r.get("scientific_name", "")).lower(), axis=1)]

    c1, c2 = st.columns([1.65, 1], gap="large")
    with c1:
        render_map(view, 610)
    with c2:
        section_title("Filtered Signals", f"{len(view)} signals match the current evidence lens")
        for _, row in view.head(6).iterrows():
            signal_card(row.to_dict())

    section_title("Signal Ledger", "Transparent feature values behind the ranking")
    cols = ["signal_id", "common_name", "scientific_name", "surprise_score", "severity", "distance_km", "recent_count", "evidence_quality", "status"]
    st.dataframe(view[cols], use_container_width=True, hide_index=True)


def species_intelligence():
    topbar(DATA.mode)
    signals = DATA.signals()
    st.markdown("## Species Intelligence")
    st.caption("Move from a ranked anomaly to its evidence trail, temporal context and review actions.")
    options = {f"{r['common_name']} · {r['scientific_name']} · {r['signal_id']}": r for _, r in signals.iterrows()}
    selected = st.selectbox("Select a signal", list(options.keys()))
    row = options[selected]

    a, b, c, d = st.columns(4)
    a.metric("Surprise", f"{row['surprise_score']:.1f}/100")
    b.metric("Distance", f"{row['distance_km']:,.0f} km")
    c.metric("Recent evidence", int(row["recent_count"]))
    d.metric("Evidence quality", f"{row['evidence_quality']:.0%}")

    st.write("")
    c1, c2 = st.columns([1.35, 1], gap="large")
    with c1:
        section_title(row["common_name"], row["scientific_name"])
        st.markdown(f"**Family:** {row.get('family','—')}  ·  **Kingdom:** {row.get('kingdom','—')}  ·  **Latest observation:** {row.get('latest_event_date','—')}")
        st.write(row.get("description") or "Species context becomes available after Wikimedia enrichment.")
        callout(
            f"This signal is ranked <strong>{row['severity']}</strong> because recent observations are geographically unusual relative to the configured historical baseline and are supported by an evidence-quality score of <strong>{row['evidence_quality']:.0%}</strong>."
        )
        st.write("")
        if st.button("Add species to Watchlist", use_container_width=True):
            ok, msg = DATA.add_watchlist(int(row["taxon_key"]), row["scientific_name"])
            (st.success if ok else st.error)(msg)
    with c2:
        section_title("Historical → Recent", "Visual direction of the observed distribution signal")
        render_map(pd.DataFrame([row]), 330)

    c1, c2 = st.columns([1.2, 1], gap="large")
    with c1:
        section_title("Observation Momentum", "Demo timeline; live mode should query the Gold annual aggregates")
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=TIMELINE["year"], y=TIMELINE["observations"], mode="lines+markers",
            line=dict(color="#76e8af", width=3), marker=dict(size=6, color="#b6f36b"),
            fill="tozeroy", fillcolor="rgba(84,230,176,.08)",
        ))
        fig.add_vrect(x0=2023.5, x1=2026.5, fillcolor="rgba(87,215,232,.06)", line_width=0, annotation_text="recent window", annotation_font_color="#88dce6")
        fig.update_layout(height=330, margin=dict(l=0,r=0,t=10,b=0), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#9db8ab", xaxis=dict(gridcolor="rgba(168,255,207,.06)"), yaxis=dict(gridcolor="rgba(168,255,207,.06)", title="Observations"))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    with c2:
        section_title("Evidence Records", "Recent occurrence records associated with this signal")
        evidence = DATA.evidence(row["signal_id"])
        if evidence.empty:
            st.info("No evidence rows are available in the current data mode.")
        else:
            st.dataframe(evidence, use_container_width=True, hide_index=True, height=285)


def investigation_lab():
    topbar(DATA.mode)
    st.markdown("## Investigation Lab")
    st.caption("Turn machine-detected signals into auditable human investigations.")
    inv = DATA.investigations()
    signals = DATA.signals()

    tabs = st.tabs(["Review Board", "Open Investigation", "Methodology"])
    with tabs[0]:
        if inv.empty:
            st.info("No investigations yet.")
        else:
            status_order = ["open", "review", "confirmed_shift", "sampling_artifact", "insufficient_evidence", "closed"]
            counts = inv["status"].value_counts().to_dict()
            cols = st.columns(3)
            for i, status in enumerate(status_order[:3]):
                with cols[i]:
                    metric_card(status.replace("_", " ").title(), str(counts.get(status, 0)), "investigation cases")
            st.write("")
            for _, r in inv.iterrows():
                st.markdown(
                    f"<div class='bf-card' style='margin:.5rem 0'><div class='bf-signal-row'><div><div class='bf-species'>{r['title']}</div><div class='bf-latin'>{r['common_name']} · {r['scientific_name']} · {r['signal_id']}</div></div><div style='text-align:right'><span class='bf-chip chip-watch'>{str(r['status']).replace('_',' ')}</span><div class='bf-latin' style='margin-top:.35rem'>{r['updated_at']}</div></div></div></div>",
                    unsafe_allow_html=True,
                )
    with tabs[1]:
        options = {f"{r['signal_id']} · {r['common_name']} · score {r['surprise_score']:.1f}": r for _, r in signals.iterrows()}
        choice = st.selectbox("Signal to investigate", list(options.keys()))
        selected = options[choice]
        title = st.text_input("Investigation title", value=f"Review {selected['common_name']} distribution signal")
        rationale = st.text_area(
            "Rationale",
            value=(
                f"Review signal {selected['signal_id']} before interpreting it as a biological range shift. "
                "Validate sampling effort, coordinate quality, taxonomic consistency and independent evidence."
            ),
            height=125,
        )
        if st.button("Create Investigation", use_container_width=True):
            ok, result = DATA.create_investigation(selected["signal_id"], title, rationale)
            if ok:
                st.success(f"Investigation created: {result}")
            else:
                st.error(result)
    with tabs[2]:
        callout("<strong>Human-in-the-loop by design.</strong> BiotaFlux never auto-confirms a range shift. The model surfaces a signal; investigators decide whether it represents a plausible distribution change, sampling artefact, insufficient evidence or a case that should remain under monitoring.")
        st.markdown("#### Review checklist")
        st.markdown("- Confirm taxonomic identity and accepted name\n- Inspect coordinate uncertainty and geospatial issues\n- Compare observation effort across baseline/recent periods\n- Search independent literature or institutional evidence\n- Avoid turning weather correlations into causal claims\n- Record reviewer rationale and outcome")


def agent_console():
    topbar(DATA.mode)
    st.markdown("## Agent Console")
    st.caption("The Agent Bricks Supervisor uses the BiotaFlux MCP server to retrieve evidence and take governed actions.")
    c1, c2 = st.columns([1.05, 1], gap="large")
    with c1:
        st.markdown(
            """
            <div class="bf-agent">
              <div class="bf-agent-label">Suggested live demo</div>
              <div class="bf-prompt">Which biodiversity signals have a surprise score above 70 and strong evidence quality?</div>
              <div class="bf-prompt">Search the evidence for descriptions related to northward range expansion.</div>
              <div class="bf-prompt">Create an investigation for the highest-priority unresolved signal. Explain why.</div>
              <div class="bf-prompt">Add the species to the watchlist and record a note that human review is required.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.write("")
        callout("The first two prompts demonstrate <strong>read/retrieval</strong>. The latter two demonstrate <strong>real writes</strong> to Lakebase, satisfying the capstone's requirement that the agent does more than answer questions.")
    with c2:
        section_title("MCP Tool Surface", "Tools designed for explicit retrieval, investigation and operational writes")
        tools = [
            ("search_species_knowledge", "Semantic retrieval", "READ"),
            ("list_surprise_signals", "Rank/filter anomaly signals", "READ"),
            ("get_signal_evidence", "Inspect occurrence evidence", "READ"),
            ("create_investigation", "Open an auditable review case", "WRITE"),
            ("add_investigation_note", "Attach reasoning/evidence", "WRITE"),
            ("update_investigation_status", "Move review workflow", "WRITE"),
            ("add_species_to_watchlist", "Create monitoring intent", "WRITE"),
            ("resolve_signal", "Record human-reviewed resolution", "WRITE"),
        ]
        for name, desc, mode in tools:
            color = "#b6f36b" if mode == "READ" else "#57d7e8"
            st.markdown(f"<div class='bf-card' style='padding:.65rem .8rem;margin:.35rem 0'><b style='color:{color}'>{name}</b><br><span style='color:#8ea99b;font-size:.75rem'>{desc} · {mode}</span></div>", unsafe_allow_html=True)

    section_title("Agent Governance", "What the system prompt forbids")
    callout("Never claim that a Surprise Score proves range expansion, invasion, population growth or climate causation. Always identify the evidence source, call the appropriate tool before asserting current project state, and require human confirmation for biological interpretation.", warning=True)


def pipeline_trust():
    topbar(DATA.mode)
    st.markdown("## Pipeline & Trust")
    st.caption("How raw biodiversity observations become reviewable signals without hiding methodological limits.")
    steps = [
        ("01", "GBIF ingestion", "Third-party occurrence API → raw JSON → Bronze Delta"),
        ("02", "Species context", "Wikimedia text/metadata → unstructured knowledge corpus"),
        ("03", "Silver quality", "Spark normalization, geospatial validation, dedupe and grid cells"),
        ("04", "Gold signals", "Spark baselines, recent centroids, novelty, displacement and Surprise Score"),
        ("05", "Operational publish", "Gold signals + evidence summaries → Lakebase"),
        ("06", "Semantic evidence", "MiniLM embeddings → Lakebase vector search / RAG"),
        ("07", "Agent actions", "Supervisor Agent → custom MCP → governed Lakebase writes"),
    ]
    for num, title, text in steps:
        st.markdown(f"<div class='bf-card' style='margin:.5rem 0;display:flex;gap:1rem;align-items:center'><div style='font-family:Manrope;font-size:1.4rem;font-weight:800;color:#b6f36b'>{num}</div><div><div class='bf-species'>{title}</div><div class='bf-latin' style='font-style:normal'>{text}</div></div></div>", unsafe_allow_html=True)

    st.write("")
    c1, c2 = st.columns(2, gap="large")
    with c1:
        section_title("Surprise Score", "Transparent and bounded")
        st.code(
            "score = 45% geographic displacement\n"
            "      + 25% novel grid-cell evidence\n"
            "      + 20% recent evidence volume\n"
            "      + 10% evidence quality\n"
            "      + optional small climate-context modifier",
            language="text",
        )
        st.caption("The score is an investigation-ranking heuristic, not a probability that a species has shifted range.")
    with c2:
        section_title("Known Limitations", "The product exposes uncertainty instead of hiding it")
        st.markdown("- GBIF observation effort is spatially and temporally uneven.\n- Citizen-science growth can mimic ecological change.\n- Coordinate/taxonomy errors can create false anomalies.\n- Historical baselines are observation baselines, not true occupancy maps.\n- Climate data is contextual evidence, not causal attribution.\n- Human expert review is required for ecological interpretation.")


PAGE = sidebar()
topbar(DATA.mode) if PAGE == "Observatory" else None

if PAGE == "Observatory":
    observatory()
elif PAGE == "Range Shift Explorer":
    explorer()
elif PAGE == "Species Intelligence":
    species_intelligence()
elif PAGE == "Investigation Lab":
    investigation_lab()
elif PAGE == "Agent Console":
    agent_console()
elif PAGE == "Pipeline & Trust":
    pipeline_trust()

footer()
