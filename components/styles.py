"""Global monochrome stylesheet for VisionLab."""

from __future__ import annotations

import streamlit as st

LIGHT_OVERRIDES = """
:root {
  --vl-bg: #F4F4F4;
  --vl-surface: #FFFFFF;
  --vl-surface-2: #EBEBEB;
  --vl-border: #D0D0D0;
  --vl-border-strong: #B5B5B5;
  --vl-text: #111111;
  --vl-text-muted: #666666;
  --vl-text-soft: #888888;
  --vl-accent: #1A1A1A;
  --vl-accent-soft: #F0F0F0;
  --vl-shadow: rgba(0, 0, 0, 0.06);
}
"""

DARK_VARS = """
:root {
  --vl-bg: #0A0A0A;
  --vl-surface: #141414;
  --vl-surface-2: #1A1A1A;
  --vl-border: #2A2A2A;
  --vl-border-strong: #3A3A3A;
  --vl-text: #F5F5F5;
  --vl-text-muted: #A0A0A0;
  --vl-text-soft: #6E6E6E;
  --vl-accent: #FFFFFF;
  --vl-accent-soft: #222222;
  --vl-shadow: rgba(0, 0, 0, 0.35);
}
"""


def inject_global_styles(theme: str = "dark") -> None:
    """Inject VisionLab theme CSS into the Streamlit app."""
    theme_vars = LIGHT_OVERRIDES if theme == "light" else DARK_VARS

    st.markdown(
        f"""
<style>
{theme_vars}

@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {{
  font-family: "IBM Plex Sans", "Segoe UI", sans-serif;
}}

.stApp {{
  background: var(--vl-bg);
  color: var(--vl-text);
}}

/* Hide default Streamlit chrome that fights the custom layout */
#MainMenu {{ visibility: hidden; }}
footer {{ visibility: hidden; }}
header[data-testid="stHeader"] {{
  background: transparent;
}}
[data-testid="stToolbar"] {{ display: none; }}
[data-testid="stDecoration"] {{ display: none; }}

/*
  Keep the left sidebar permanently visible on desktop.
  Previous CSS hid stSidebarCollapsedControl, so a collapsed sidebar
  could not be reopened — that made navigation appear "missing".
*/
/*
  Sidebar height bug:
  Nested min-height:100vh on header + content made the scroll area taller
  than the viewport (long scrollbar thumb). Only the outer sidebar is 100vh.
*/
section[data-testid="stSidebar"] {{
  background: var(--vl-surface) !important;
  border-right: 1px solid var(--vl-border) !important;
  min-width: 280px !important;
  max-width: 300px !important;
  height: 100vh !important;
  max-height: 100vh !important;
  overflow: hidden !important;
  transform: none !important;
  margin-left: 0 !important;
  visibility: visible !important;
  opacity: 1 !important;
  display: flex !important;
  flex-direction: column !important;
}}

section[data-testid="stSidebar"][aria-expanded="false"],
section[data-testid="stSidebar"][aria-expanded="true"] {{
  transform: none !important;
  visibility: visible !important;
}}

div[data-testid="stSidebarContent"] {{
  display: flex !important;
  flex-direction: column !important;
  visibility: visible !important;
  flex: 1 1 auto !important;
  height: auto !important;
  min-height: 0 !important;
  max-height: none !important;
  overflow-x: hidden !important;
  overflow-y: auto !important;
  scrollbar-gutter: auto !important;
}}

/* Keep the reopen control available if Streamlit still collapses. */
[data-testid="stSidebarCollapsedControl"] {{
  display: flex !important;
  visibility: visible !important;
  z-index: 1000 !important;
}}

/*
  SIDEBAR FLEX COLUMN
  Branding → Navigation → [grow] → Focus → Footer
  Children use height:auto / min-height:0 — never another 100vh.
*/
section[data-testid="stSidebar"] > div {{
  padding: 0.35rem 0.85rem 0.85rem 0.85rem !important;
  background: var(--vl-surface);
  flex: 1 1 auto !important;
  height: auto !important;
  min-height: 0 !important;
  max-height: 100% !important;
  display: flex !important;
  flex-direction: column !important;
  box-sizing: border-box !important;
  overflow: hidden !important;
}}

section[data-testid="stSidebar"] [data-testid="stSidebarContent"] > div,
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{
  display: flex !important;
  flex-direction: column !important;
  flex: 1 1 auto !important;
  min-height: 0 !important;
  height: auto !important;
  max-height: 100% !important;
  gap: 0.65rem !important;
  overflow: hidden !important;
}}

section[data-testid="stSidebar"] [data-testid="element-container"] {{
  flex: 0 0 auto;
}}

/* Flex grow spacer between Navigation and Focus card */
section[data-testid="stSidebar"] [data-testid="element-container"]:has(.vl-sidebar-grow),
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"]:has(.vl-sidebar-grow) {{
  flex: 1 1 auto !important;
  min-height: 0.75rem !important;
  margin: 0 !important;
  padding: 0 !important;
}}

.vl-sidebar-grow {{
  width: 100%;
  min-height: 0.75rem;
  flex: 1 1 auto;
}}

/* Focus sits above the footer, after the grow region */
section[data-testid="stSidebar"] [data-testid="element-container"]:has(.vl-sidebar-focus),
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"]:has(.vl-sidebar-focus) {{
  flex: 0 0 auto !important;
  margin-top: 0.15rem !important;
}}

/* Footer near bottom — no second 100vh, no extra scroll inflation */
section[data-testid="stSidebar"] [data-testid="element-container"]:has(.vl-side-footer),
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"]:has(.vl-side-footer) {{
  flex: 0 0 auto !important;
  margin-top: 0.75rem !important;
  padding-top: 0.35rem !important;
  padding-bottom: 0.15rem !important;
}}

section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{
  color: var(--vl-text);
}}

/* Collapse Streamlit sidebar chrome so branding can sit near the top */
[data-testid="stSidebarHeader"] {{
  height: 1.75rem !important;
  min-height: 1.75rem !important;
  max-height: 1.75rem !important;
  margin: 0 !important;
  margin-bottom: 0 !important;
  padding: 0.15rem 0.25rem !important;
  overflow: hidden !important;
  flex: 0 0 auto !important;
}}

[data-testid="stSidebarNav"],
[data-testid="stSidebarNavItems"],
[data-testid="stLogo"] {{
  display: none !important;
  height: 0 !important;
  margin: 0 !important;
  padding: 0 !important;
}}

section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] {{
  margin: 0 !important;
  padding: 0 !important;
}}

.block-container {{
  padding-top: 1rem !important;
  padding-bottom: 2rem !important;
  padding-left: 1.75rem !important;
  padding-right: 1.75rem !important;
  max-width: 1120px;
}}

/* Prevent st.html hero wrappers from expanding the main page height */
div[data-testid="stHtml"],
iframe[data-testid="stHtml"],
.stHtml {{
  max-height: 240px !important;
  overflow: hidden !important;
}}

section[data-testid="stMain"] [data-testid="stVerticalBlock"] {{
  gap: 0.75rem !important;
}}

section[data-testid="stMain"] [data-testid="element-container"]:has(.vl-hero) {{
  max-height: 240px !important;
  overflow: hidden !important;
}}

/* 1. Branding */
.vl-brand {{
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 0.7rem;
  margin: 0;
  padding: 0.15rem 0.1rem 0;
  flex: 0 0 auto;
}}

.vl-logo {{
  width: 38px;
  height: 38px;
  border-radius: 10px;
  border: 1px solid var(--vl-border-strong);
  background: var(--vl-surface-2);
  display: grid;
  place-items: center;
  flex: 0 0 auto;
}}

.vl-logo svg {{
  width: 24px;
  height: 24px;
  display: block;
}}

.vl-brand-text {{
  min-width: 0;
}}

.vl-brand-title {{
  font-size: 1.2rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--vl-text);
  line-height: 1.1;
}}

.vl-brand-subtitle {{
  font-size: 0.72rem;
  color: var(--vl-text-muted);
  margin-top: 0.15rem;
  line-height: 1.25;
}}

/* Extra space: branding → NAVIGATION heading (on top of flex gap) */
section[data-testid="stSidebar"] [data-testid="element-container"]:has(.vl-brand) {{
  margin-bottom: 0.65rem !important;
}}

/* 2. Navigation */
.vl-nav-section {{
  margin: 0;
  padding: 0;
}}

.vl-nav-label {{
  font-size: 0.66rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--vl-text-soft);
  margin: 0 0.15rem;
  padding: 0 0 0.15rem 0;
  font-weight: 600;
}}

/* Clear separation: NAVIGATION heading → Dashboard */
section[data-testid="stSidebar"] [data-testid="element-container"]:has(.vl-nav-section),
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"]:has(.vl-nav-label) {{
  margin-bottom: 0.85rem !important;
}}

/*
  Nav item spacing — Streamlit flex gap is unreliable between button wrappers.
  Enforce ~28px between every navigation button with spacers + margins.
*/
section[data-testid="stSidebar"] [data-testid="element-container"]:has(.vl-nav-spacer),
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"]:has(.vl-nav-spacer) {{
  flex: 0 0 auto !important;
  margin: 0 !important;
  padding: 0 !important;
  min-height: 0.55rem !important;
}}

.vl-nav-spacer {{
  display: block;
  width: 100%;
  height: 0.55rem;
  margin: 0;
  padding: 0;
}}

section[data-testid="stSidebar"] [data-testid="element-container"]:has([data-testid="stButton"]) {{
  margin-top: 0 !important;
  margin-bottom: 0 !important;
  padding-bottom: 0 !important;
}}

section[data-testid="stSidebar"] div[data-testid="stButton"] {{
  margin: 0 !important;
  padding: 0 !important;
}}

/* Kill Streamlit's reserved scrollbar gutter that paints a long fake track */
section[data-testid="stSidebar"],
section[data-testid="stSidebar"] [data-testid="stSidebarContent"],
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{
  scrollbar-gutter: auto !important;
}}

section[data-testid="stSidebar"] [data-testid="stSidebarContent"]::-webkit-scrollbar {{
  width: 6px;
}}

section[data-testid="stSidebar"] [data-testid="stSidebarContent"]::-webkit-scrollbar-thumb {{
  background: #3a3a3a;
  border-radius: 4px;
}}

section[data-testid="stSidebar"] div[data-testid="stButton"] > button {{
  width: 100%;
  display: inline-flex !important;
  align-items: center !important;
  justify-content: flex-start !important;
  background: var(--vl-surface-2) !important;
  color: var(--vl-text-muted) !important;
  border: 1px solid var(--vl-border) !important;
  border-radius: 10px !important;
  padding: 0.85rem 0.9rem !important;
  min-height: 3rem !important;
  height: auto !important;
  font-weight: 500 !important;
  font-size: 0.9rem !important;
  line-height: 1.2 !important;
  transition: background 0.15s ease, color 0.15s ease, border-color 0.15s ease;
}}

section[data-testid="stSidebar"] div[data-testid="stButton"] > button:hover {{
  background: var(--vl-accent-soft) !important;
  color: var(--vl-text) !important;
  border-color: var(--vl-border) !important;
}}

section[data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="primary"] {{
  background: #2A2A2A !important;
  color: var(--vl-text) !important;
  border-color: var(--vl-border-strong) !important;
  font-weight: 600 !important;
}}

/* 3. Focus card */
.vl-sidebar-focus {{
  margin: 0;
  padding: 0;
}}

.vl-side-card {{
  margin: 0 0.05rem;
  padding: 0.9rem 0.95rem;
  border-radius: 12px;
  border: 1px solid var(--vl-border);
  background: var(--vl-surface-2);
}}

.vl-side-card-kicker {{
  font-size: 0.68rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--vl-text-soft);
  font-weight: 600;
}}

.vl-side-card-title {{
  font-size: 0.92rem;
  font-weight: 600;
  color: var(--vl-text);
  margin-top: 0.35rem;
  line-height: 1.3;
}}

.vl-side-card-copy {{
  margin-top: 0.35rem;
  font-size: 0.75rem;
  color: var(--vl-text-muted);
  line-height: 1.4;
}}

/* 4. Footer */
.vl-side-footer {{
  margin: 0;
  padding: 0.2rem 0.3rem 0.1rem 0.3rem;
  color: var(--vl-text-soft);
  font-size: 0.7rem;
  line-height: 1.5;
}}

/* Header */
.vl-topbar {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 1.25rem;
}}

.vl-search-hint {{
  color: var(--vl-text-soft);
  font-size: 0.8rem;
  margin-top: 0.35rem;
}}

div[data-testid="stTextInput"] input {{
  background: var(--vl-surface-2) !important;
  border: 1px solid var(--vl-border) !important;
  border-radius: 12px !important;
  color: var(--vl-text) !important;
  padding: 0.7rem 0.9rem !important;
}}

div[data-testid="stTextInput"] input::placeholder {{
  color: var(--vl-text-soft) !important;
}}

/*
  Hero banner — lens is a CSS background only (never an in-flow <img>).
  Fixed height prevents page-length blowouts.
*/
.vl-hero {{
  position: relative !important;
  overflow: hidden !important;
  isolation: isolate;
  border: 1px solid var(--vl-border);
  border-radius: 16px;
  margin-bottom: 1.1rem;
  min-height: 200px !important;
  max-height: 230px !important;
  height: 220px !important;
  box-sizing: border-box !important;
}}

.vl-hero-copy {{
  position: relative;
  z-index: 2;
  width: min(100%, 34rem);
  max-width: 52%;
}}

.vl-hero-title {{
  font-size: clamp(1.55rem, 2.6vw, 2.05rem);
  font-weight: 700;
  letter-spacing: -0.03em;
  color: var(--vl-text);
  margin: 0 0 0.5rem 0;
  line-height: 1.15;
}}

.vl-hero-subtitle {{
  color: var(--vl-text-muted);
  font-size: 0.98rem;
  line-height: 1.5;
  margin: 0;
  max-width: 40ch;
}}

/* Legacy class — keep harmless if old markup is cached */
.vl-hero-lens {{
  display: none !important;
}}

/* Panels / cards */
.vl-panel {{
  background: var(--vl-surface);
  border: 1px solid var(--vl-border);
  border-radius: 16px;
  padding: 1.15rem 1.2rem 1.3rem 1.2rem;
  margin-bottom: 1.2rem;
}}

.vl-panel-header {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  margin-bottom: 0.35rem;
}}

.vl-panel-title {{
  display: flex;
  align-items: center;
  gap: 0.55rem;
  font-size: 1.12rem;
  font-weight: 600;
  color: var(--vl-text);
  letter-spacing: -0.01em;
}}

.vl-badge {{
  display: inline-flex;
  align-items: center;
  padding: 0.28rem 0.7rem;
  border-radius: 999px;
  border: 1px solid var(--vl-border);
  background: var(--vl-surface-2);
  color: var(--vl-text-muted);
  font-size: 0.75rem;
  font-weight: 500;
  white-space: nowrap;
}}

.vl-upload-panel {{
  border: 1px solid var(--vl-border);
  border-radius: 14px;
  background: var(--vl-surface);
  padding: 0.85rem 1rem 0.35rem 1rem;
  margin: 0.35rem 0 0.55rem 0;
}}

.vl-upload-label {{
  font-size: 0.72rem;
  letter-spacing: 0.07em;
  text-transform: uppercase;
  color: var(--vl-text-soft);
  font-weight: 600;
  margin: 0 0 0.35rem 0;
}}

.vl-upload-hint {{
  color: var(--vl-text-muted);
  font-size: 0.82rem;
  line-height: 1.45;
  margin-bottom: 0.35rem;
}}

.vl-library-meta {{
  color: var(--vl-text-soft);
  font-size: 0.8rem;
  padding-top: 1.85rem;
}}

.vl-library-meta code {{
  font-family: "IBM Plex Mono", monospace;
  font-size: 0.78rem;
  color: var(--vl-text-muted);
}}

.vl-docx-viewer-shell {{
  border: 1px solid var(--vl-border);
  border-radius: 12px 12px 0 0;
  background: var(--vl-surface-2);
  padding: 0.65rem 0.9rem;
  margin-top: 0.75rem;
}}

.vl-docx-viewer-title {{
  color: var(--vl-text);
  font-size: 0.82rem;
  font-weight: 600;
  letter-spacing: 0.02em;
}}

.vl-docx-preview-body {{
  border: 1px solid var(--vl-border);
  border-top: none;
  background: var(--vl-surface);
  padding: 0.85rem 1rem 1rem;
  margin-bottom: 0.75rem;
  color: var(--vl-text);
  font-size: 0.9rem;
  line-height: 1.55;
}}

.vl-docx-preview-body p {{
  margin: 0 0 0.35rem 0;
}}

.vl-doc-card {{
  background: var(--vl-surface);
  border: 1px solid var(--vl-border);
  border-radius: 14px;
  padding: 0.95rem 1rem 0.35rem 1rem;
  margin-bottom: 0.35rem;
  box-shadow: 0 6px 18px var(--vl-shadow);
}}

.vl-doc-card-top {{
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  margin-bottom: 0.55rem;
}}

.vl-doc-icon {{
  flex: 0 0 auto;
  width: 40px;
  height: 40px;
  border-radius: 10px;
  border: 1px solid var(--vl-border);
  background: var(--vl-surface-2);
  display: grid;
  place-items: center;
}}

.vl-doc-body {{
  min-width: 0;
  flex: 1;
}}

.vl-doc-name {{
  font-size: 0.9rem;
  font-weight: 600;
  color: var(--vl-text);
  line-height: 1.35;
  overflow-wrap: anywhere;
  word-break: break-word;
  margin-bottom: 0.4rem;
}}

.vl-doc-meta {{
  color: var(--vl-text-muted);
  font-size: 0.75rem;
  display: flex;
  align-items: center;
  gap: 0.35rem;
  flex-wrap: wrap;
  line-height: 1.4;
}}

.vl-chip {{
  display: inline-flex;
  align-items: center;
  padding: 0.12rem 0.45rem;
  border-radius: 6px;
  border: 1px solid var(--vl-border);
  background: var(--vl-surface-2);
  color: var(--vl-text);
  font-size: 0.68rem;
  font-weight: 600;
  letter-spacing: 0.04em;
}}

/* —— Dedicated DOCX / PDF document viewer —— */
.vl-viewer-header {{
  border: 1px solid var(--vl-border);
  border-radius: 14px;
  background: var(--vl-surface);
  padding: 1rem 1.15rem 1.05rem;
  margin-bottom: 0.85rem;
}}

.vl-viewer-kicker {{
  font-size: 0.7rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--vl-text-soft);
  margin-bottom: 0.35rem;
}}

.vl-viewer-filename {{
  font-size: 1.15rem;
  font-weight: 650;
  color: var(--vl-text);
  line-height: 1.35;
  overflow-wrap: anywhere;
  margin-bottom: 0.4rem;
}}

.vl-viewer-meta {{
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
  align-items: center;
  color: var(--vl-text-muted);
  font-size: 0.82rem;
}}

.vl-viewer-dot {{
  color: var(--vl-text-soft);
}}

.vl-viewer-toolbar-sticky {{
  position: sticky;
  top: 0.35rem;
  z-index: 40;
  border: 1px solid var(--vl-border-strong);
  border-radius: 12px;
  background: #161616;
  padding: 0.7rem 0.8rem 0.45rem;
  margin: 0.25rem 0 0.9rem;
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.35);
}}

.vl-viewer-toolbar-label {{
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 2.4rem;
  color: #E8E8E8;
  font-size: 0.82rem;
  font-weight: 600;
  font-family: "IBM Plex Mono", monospace;
}}

/* Real page stack — one HTML block (not empty Streamlit wrapper divs). */
.vl-doc-stage {{
  background: #2B2B2B;
  border: 1px solid #3A3A3A;
  border-radius: 14px;
  padding: 1rem 0.85rem 1.25rem;
  max-height: 75vh;
  overflow-x: auto;
  overflow-y: auto;
  box-sizing: border-box;
}}

.vl-doc-stage-inner {{
  width: 100%;
  max-width: 100%;
  margin: 0 auto;
  box-sizing: border-box;
}}

.vl-doc-page {{
  width: 100%;
  margin: 0 0 1.1rem 0;
  text-align: center;
  box-sizing: border-box;
}}

.vl-doc-page:last-child {{
  margin-bottom: 0.15rem;
}}

.vl-doc-page-label {{
  color: #B0B0B0;
  font-size: 0.7rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  margin-bottom: 0.4rem;
  font-family: "IBM Plex Mono", monospace;
}}

.vl-doc-page-img {{
  display: block;
  margin: 0 auto;
  background: #FFFFFF;
  border: 1px solid #C8C8C8;
  box-shadow: 0 12px 28px rgba(0, 0, 0, 0.35);
  /* width is set inline from zoom (100% = Fit Width). Do not override. */
  height: auto !important;
  object-fit: contain;
}}

.vl-doc-page.is-active .vl-doc-page-img {{
  outline: 1px solid #8E8E8E;
}}

.vl-doc-page-error {{
  color: #F0C0C0;
  padding: 0.75rem;
  text-align: center;
}}

.vl-empty {{
  border: 1px dashed var(--vl-border-strong);
  border-radius: 14px;
  padding: 1.5rem 1.25rem;
  color: var(--vl-text-muted);
  background: var(--vl-surface);
  line-height: 1.55;
  margin-top: 0.35rem;
}}

.vl-empty-title {{
  color: var(--vl-text);
  font-weight: 600;
  font-size: 1rem;
  margin-bottom: 0.4rem;
}}

.vl-empty p {{
  margin: 0;
}}

.vl-empty code {{
  font-family: "IBM Plex Mono", monospace;
  font-size: 0.82rem;
  color: var(--vl-text);
}}

.vl-detail-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 0.85rem;
  margin-bottom: 0.85rem;
}}

.vl-detail-label {{
  display: block;
  font-size: 0.7rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--vl-text-soft);
  margin-bottom: 0.2rem;
}}

.vl-detail-value {{
  color: var(--vl-text);
  font-size: 0.9rem;
  overflow-wrap: anywhere;
}}

.vl-detail-note {{
  color: var(--vl-text-muted);
  font-size: 0.85rem;
  line-height: 1.5;
  margin: 0;
}}

.vl-section-title {{
  font-size: 1.35rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--vl-text);
  margin: 0 0 0.35rem 0;
}}

.vl-section-sub {{
  color: var(--vl-text-muted);
  margin-bottom: 1.1rem;
  line-height: 1.5;
}}

.vl-placeholder-box {{
  border: 1px dashed var(--vl-border-strong);
  border-radius: 14px;
  background: var(--vl-surface-2);
  padding: 1.1rem 1rem;
  color: var(--vl-text-muted);
  min-height: 110px;
  margin-bottom: 0.85rem;
}}

.vl-placeholder-label {{
  font-size: 0.72rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--vl-text-soft);
  font-weight: 600;
  margin-bottom: 0.45rem;
}}

.vl-exp-card {{
  border: 1px solid var(--vl-border);
  border-radius: 14px;
  background: var(--vl-surface-2);
  padding: 1rem 1.05rem;
  height: 100%;
  margin-bottom: 0.85rem;
}}

.vl-exp-card h4 {{
  margin: 0 0 0.35rem 0;
  color: var(--vl-text);
  font-size: 1rem;
}}

.vl-exp-card p {{
  margin: 0;
  color: var(--vl-text-muted);
  font-size: 0.85rem;
  line-height: 1.45;
}}

.vl-about-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 0.85rem;
}}

.vl-about-item {{
  border: 1px solid var(--vl-border);
  border-radius: 14px;
  background: var(--vl-surface-2);
  padding: 1rem;
}}

.vl-about-item h4 {{
  margin: 0 0 0.4rem 0;
  color: var(--vl-text);
}}

.vl-about-item p, .vl-about-item li {{
  color: var(--vl-text-muted);
  font-size: 0.9rem;
  line-height: 1.5;
}}

.vl-footer-bar {{
  margin-top: 1.5rem;
  padding-top: 0.9rem;
  border-top: 1px solid var(--vl-border);
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  color: var(--vl-text-soft);
  font-size: 0.72rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  flex-wrap: wrap;
}}

.vl-dots {{
  display: flex;
  gap: 0.35rem;
}}

.vl-dot {{
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--vl-border-strong);
}}

.vl-dot.active {{
  background: var(--vl-text-muted);
}}

/* Streamlit widget restyle */
div[data-testid="stButton"] > button {{
  border-radius: 10px;
  border: 1px solid var(--vl-border-strong);
  background: var(--vl-surface-2);
  color: var(--vl-text);
  font-weight: 500;
}}

div[data-testid="stButton"] > button:hover {{
  border-color: var(--vl-text-soft);
  background: var(--vl-accent-soft);
}}

div[data-testid="stDownloadButton"] > button {{
  border-radius: 10px;
  border: 1px solid var(--vl-border-strong);
  background: var(--vl-surface-2);
  color: var(--vl-text);
  width: 100%;
}}

[data-testid="stFileUploader"] {{
  border: 1px dashed var(--vl-border-strong);
  border-radius: 14px;
  padding: 0.5rem;
  background: var(--vl-surface-2);
}}

[data-testid="stAlert"] {{
  border-radius: 12px;
}}

@media (max-width: 900px) {{
  .vl-hero {{
    height: 240px !important;
    max-height: 240px !important;
  }}
  .vl-hero-copy {{
    max-width: 70%;
  }}
  .block-container {{
    padding-left: 1rem !important;
    padding-right: 1rem !important;
  }}
}}
</style>
        """,
        unsafe_allow_html=True,
    )
