from __future__ import annotations

import html
from typing import Iterable

import streamlit as st

from app.styles import logo_svg


def topbar(data_mode: str = "LIVE"):
    mode = html.escape(data_mode.upper())
    st.markdown(
        f"""
        <div class="bf-topbar">
          <div class="bf-brand">
            <div class="bf-mark">{logo_svg()}</div>
            <div>
              <div class="bf-title">BiotaFlux</div>
              <div class="bf-subtitle">Biodiversity Change Intelligence</div>
            </div>
          </div>
          <div class="bf-live"><span class="bf-dot"></span>{mode} · Evidence-aware</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def hero():
    st.markdown(
        """
        <section class="bf-hero">
          <div class="bf-eyebrow">AI Observatory for Emerging Biodiversity Shifts</div>
          <h1>Detect when life begins to move beyond where history says it should be.</h1>
          <p>
            BiotaFlux combines large-scale occurrence records, ecological context and evidence-aware AI
            to surface unusual species distribution signals — without confusing observation patterns with causation.
          </p>
          <div class="bf-kicker">✦ Spark intelligence · Lakebase operations · Semantic evidence · Agentic investigation</div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def metric_card(label: str, value: str, foot: str, accent: bool = False):
    cls = "bf-metric-value bf-accent" if accent else "bf-metric-value"
    st.markdown(
        f"""
        <div class="bf-card bf-metric">
          <div class="bf-metric-label">{html.escape(label)}</div>
          <div class="{cls}">{html.escape(str(value))}</div>
          <div class="bf-metric-foot">{html.escape(foot)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_title(title: str, subtitle: str = ""):
    st.markdown(
        f'<div class="bf-section-title">{html.escape(title)}</div><div class="bf-section-sub">{html.escape(subtitle)}</div>',
        unsafe_allow_html=True,
    )


def signal_card(row: dict):
    severity = str(row.get("severity", "watch"))
    chip = severity if severity in {"exceptional", "high", "emerging", "watch"} else "watch"
    common = row.get("common_name") or row.get("scientific_name") or "Unknown taxon"
    latin = row.get("scientific_name") or ""
    distance = float(row.get("distance_km") or 0)
    score = float(row.get("surprise_score") or 0)
    st.markdown(
        f"""
        <div class="bf-signal">
          <div class="bf-signal-row">
            <div>
              <div class="bf-species">{html.escape(str(common))}<span class="bf-chip chip-{chip}">{html.escape(severity)}</span></div>
              <div class="bf-latin">{html.escape(str(latin))}</div>
            </div>
            <div style="text-align:right"><div class="bf-score">{score:.1f}</div><div class="bf-latin">surprise score</div></div>
          </div>
          <div style="margin-top:.65rem;color:#9db8ab;font-size:.75rem">{distance:,.0f} km from baseline centroid · {int(row.get('recent_count') or 0)} recent observations · evidence {float(row.get('evidence_quality') or 0):.0%}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def callout(text: str, warning: bool = False):
    cls = "bf-callout bf-warning" if warning else "bf-callout"
    st.markdown(f'<div class="{cls}">{text}</div>', unsafe_allow_html=True)


def footer():
    st.markdown(
        """
        <div class="bf-footer">
          <span>BiotaFlux · Databricks AI Bootcamp Capstone</span>
          <span>GBIF + Wikimedia + Open-Meteo · Spark + Lakebase + MCP + Agent Bricks</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
