"""Page footer: link to the Uptrend Analyzer skill (Claude Trading Skills).

Same wording and look as the AI note on the Market Breadth Analysis page
(https://tradermonty.github.io/market-breadth-analysis/).
"""

UPTREND_ANALYZER_SKILL_URL = (
    "https://tradermonty.github.io/claude-trading-skills/en/skills/uptrend-analyzer/"
)


def ai_skill_note_html() -> str:
    return (
        '<p style="text-align:center;color:#777;font-size:0.85em;margin:18px 0 4px;line-height:1.5;">'
        "Want to analyze this uptrend data with AI? "
        f'<a href="{UPTREND_ANALYZER_SKILL_URL}" target="_blank" rel="noopener" '
        'style="color:#0366d6;text-decoration:none;">'
        "Try the Uptrend Analyzer skill for Claude &rarr;</a></p>"
    )


def render_ai_skill_note() -> None:
    import streamlit as st

    st.markdown(ai_skill_note_html(), unsafe_allow_html=True)


# Daily one-minute explainer pages written by Claude and published to GitHub Pages
# (see run_explainer.py). The app links the English page only.
EXPLAINER_URL = "https://tradermonty.github.io/uptrend-dashboard/"


def explainer_link_html() -> str:
    # A filled button like the Market Breadth page's, so it is noticed, but inline and
    # small (not full width) so the KPI cards above stay the main focus.
    button = (
        "display:inline-block;background:#2f66d0;color:#fff;font-size:0.9em;"
        "font-weight:600;padding:6px 14px;border-radius:6px;text-decoration:none;"
    )
    return (
        '<div style="margin:4px 0 12px;">'
        f'<a class="explainer-btn" href="{EXPLAINER_URL}latest/en.html" '
        f'target="_blank" rel="noopener" style="{button}">'
        "Today's Uptrend Ratio, Explained Simply &rarr;</a>"
        '<div style="color:#777;font-size:0.8em;margin-top:4px;">'
        "A plain-English read of today's chart, updated daily</div></div>"
    )


def render_explainer_link() -> None:
    import streamlit as st

    st.markdown(explainer_link_html(), unsafe_allow_html=True)
