"""Turn every line of text in the profile art into SVG outlines, stored in glyphs.json.

GitHub can't load web fonts inside an SVG image, so the letters are drawn as shapes.
Run this only when you change a line of text. The daily build doesn't need fonts.

    npm i @fontsource/fraunces @fontsource/ibm-plex-mono
    pip install fonttools uharfbuzz brotli
    FONT_DIR=./node_modules/@fontsource python sky/make_glyphs.py
"""
import json
import os
import re

from textpath import measure, text_path

SERIF_LIGHT, SERIF, SERIF_IT, SERIF_IT4, MONO = "fraunces:300:normal", "fraunces:400:normal", "fraunces:300:italic", "fraunces:400:italic", "ibm-plex-mono:400:normal"

TEXTS = {
    "name": ("Damond Rivera", SERIF_LIGHT, 92, -1.5),
    "tag1": ("I measure what happens on the web,", SERIF_IT4, 31, 0),
    "tag2": ("and build small tools for the hours around it.", SERIF_IT4, 31, 0),
    "caption": ("this ridge is my GitHub activity over the last 24 weeks", MONO, 16, 0),
    "footer": ("Thanks for stopping by. See you around!", SERIF_IT, 28, 0),
    "stage1": ("Collection", SERIF, 48, -0.5),
    "stage2": ("Analysis", SERIF, 48, -0.5),
    "stage3": ("Activation", SERIF, 48, -0.5),
    "repo1": ("portfolio-analytics", MONO, 21, 0),
    "repo2": ("ecommerce-funnel-analysis", MONO, 21, 0),
    "repo3": ("ga4-reporting-automation", MONO, 21, 0),
    "desc1a": ("GTM and GA4", SERIF_LIGHT, 27, 0),
    "desc1b": ("on a SaaS demo", SERIF_LIGHT, 27, 0),
    "desc2a": ("80k events, a SQL", SERIF_LIGHT, 27, 0),
    "desc2b": ("funnel, Tableau", SERIF_LIGHT, 27, 0),
    "desc3a": ("a weekly report", SERIF_LIGHT, 27, 0),
    "desc3b": ("that rebuilds itself", SERIF_LIGHT, 27, 0),
}
STACK = {
    "Measure": ["Google Analytics 4", "Google Tag Manager", "Consent Mode v2", "dataLayer design", "Tag QA"],
    "Analyze": ["SQL and MySQL", "BigQuery", "Python and pandas", "Tableau", "Power BI", "Excel"],
    "Build": ["TypeScript", "Svelte 5", "Tauri 2", "JavaScript", "HTML and CSS", "Godot"],
    "Automate": ["GitHub Actions", "Playwright", "Python scripting", "Git", "Linux"],
}
for i, (head, items) in enumerate(STACK.items()):
    TEXTS[f"head{i}"] = (head, SERIF, 40, -0.3)
    for j, it in enumerate(items):
        TEXTS[f"item{i}_{j}"] = (it, SERIF_LIGHT, 25, 0)

out = {"stack": [len(v) for v in STACK.values()]}
for key, (text, font, size, tracking) in TEXTS.items():
    d = re.sub(r"(\d+\.\d)\d+", r"\1", text_path(text, font, size, 0, 0, tracking=tracking))
    out[key] = {"text": text, "w": round(measure(text, font, size, tracking), 1), "d": d}

here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "glyphs.json"), "w") as f:
    json.dump(out, f, separators=(",", ":"))
print(f"{len(TEXTS)} lines outlined")
