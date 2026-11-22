"""Dashboard hero section."""

from __future__ import annotations

import base64
from pathlib import Path

import streamlit as st

ASSETS = Path(__file__).resolve().parent.parent / "assets"
HERO_LENS_PNG = ASSETS / "hero-lens.png"


def _lens_data_uri() -> str:
    data = HERO_LENS_PNG.read_bytes()
    encoded = base64.b64encode(data).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def render_hero(
    title: str = "Computer Vision Laboratory",
    subtitle: str = "Explore, experiment, and learn the fundamentals of computer vision.",
) -> None:
    """Render a wide monochrome hero with integrated lens artwork.

    The lens is a CSS background (not an <img> in document flow) so it cannot
    expand page height the way a 900px image would if absolute positioning fails.
    """
    if not HERO_LENS_PNG.is_file():
        st.error("Hero artwork missing: assets/hero-lens.png")
        st.markdown(f"### {title}")
        st.caption(subtitle)
        return

    lens_uri = _lens_data_uri()

    # Inline size constraints are intentional: st.html content must not depend
    # solely on external CSS to prevent layout blowouts.
    st.html(
        f"""
        <div class="vl-hero" style="
          position: relative;
          overflow: hidden;
          min-height: 200px;
          max-height: 230px;
          height: 220px;
          box-sizing: border-box;
          background-color: #141414;
          background-image:
            linear-gradient(90deg, #141414 0%, rgba(20,20,20,0.92) 42%, rgba(20,20,20,0.25) 62%, transparent 78%),
            url('{lens_uri}');
          background-repeat: no-repeat, no-repeat;
          background-position: left center, right -4% center;
          background-size: auto, auto 118%;
        ">
          <div class="vl-hero-copy" style="
            position: relative;
            z-index: 2;
            max-width: 52%;
            padding: 1.5rem 1.5rem 1.5rem 1.6rem;
          ">
            <h1 class="vl-hero-title" style="
              margin: 0 0 0.5rem 0;
              color: #F5F5F5;
              font-size: clamp(1.55rem, 2.6vw, 2.05rem);
              font-weight: 700;
              letter-spacing: -0.03em;
              line-height: 1.15;
            ">{title}</h1>
            <p class="vl-hero-subtitle" style="
              margin: 0;
              color: #A0A0A0;
              font-size: 0.98rem;
              line-height: 1.5;
              max-width: 40ch;
            ">{subtitle}</p>
          </div>
        </div>
        """
    )
