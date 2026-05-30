"""PDF rendering for the CV bot.

Two templates available, selected via `cv_template`:

- **minimal**  — clean two-column sidebar (name + contact + skills on left,
  work/education on the right). The original v1 layout.
- **detailed** — richer two-column with a circular photo, structured
  PERSONAL INFO and LANGUAGES sections in the sidebar (with proficiency bars),
  PROFILE summary and TECHNICAL SKILLS in the main column.

Both render at A4. Sidebar background colour comes from the chosen palette;
the same palette object also drives the accent colour used for main-column
section headings.
"""

from __future__ import annotations

import html
import io
import logging
import os
from dataclasses import dataclass
from typing import Iterable, Optional

from reportlab.lib.colors import Color, HexColor
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageTemplate,
    Paragraph,
    Spacer,
)

import config
from i18n import t

log = logging.getLogger(__name__)

_FONT_REGULAR = "CVFont"
_FONT_BOLD = "CVFont-Bold"
_FONT_ITALIC = "CVFont-Italic"


# ---------------------------------------------------------------------------
# Font registration
# ---------------------------------------------------------------------------

def _register_font(name: str, path: str) -> None:
    """Register a TTF or TTC. For .ttc collections we try subfont 0..3."""
    if path.lower().endswith(".ttc"):
        last_err: Optional[Exception] = None
        for idx in range(4):
            try:
                pdfmetrics.registerFont(TTFont(name, path, subfontIndex=idx))
                return
            except Exception as e:  # noqa: BLE001
                last_err = e
                continue
        raise RuntimeError(f"Could not register any subfont from {path}: {last_err}")
    pdfmetrics.registerFont(TTFont(name, path))


try:
    _register_font(_FONT_REGULAR, config.FONT_REGULAR_PATH)
    _register_font(_FONT_BOLD, config.FONT_BOLD_PATH)
    _register_font(_FONT_ITALIC, config.FONT_REGULAR_PATH)
    _FONT_OK = True
except Exception as e:  # noqa: BLE001
    log.warning("PDF font registration failed (%s) — falling back to Helvetica. "
                "Non-Latin glyphs will not render correctly.", e)
    _FONT_REGULAR = "Helvetica"
    _FONT_BOLD = "Helvetica-Bold"
    _FONT_ITALIC = "Helvetica-Oblique"
    _FONT_OK = False


# ---------------------------------------------------------------------------
# Palettes & templates
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Palette:
    key: str
    sidebar_bg: Color
    sidebar_fg: Color
    sidebar_muted: Color
    accent: Color
    body_fg: Color


PALETTES: dict[str, Palette] = {
    "navy": Palette("navy",
        HexColor("#1f3a5f"), HexColor("#ffffff"), HexColor("#cfd9e8"),
        HexColor("#1f3a5f"), HexColor("#222831")),
    "burgundy": Palette("burgundy",
        HexColor("#6e1f2e"), HexColor("#ffffff"), HexColor("#e8d2d7"),
        HexColor("#6e1f2e"), HexColor("#2a2326")),
    "forest": Palette("forest",
        HexColor("#264e3d"), HexColor("#ffffff"), HexColor("#cde0d6"),
        HexColor("#264e3d"), HexColor("#222831")),
    "charcoal": Palette("charcoal",
        HexColor("#2b2e33"), HexColor("#ffffff"), HexColor("#cdd0d5"),
        HexColor("#c69a3b"), HexColor("#222831")),
}

PALETTE_ORDER = ["navy", "burgundy", "forest", "charcoal"]
DEFAULT_PALETTE = "navy"

TEMPLATES = ("minimal", "detailed")
DEFAULT_TEMPLATE = "minimal"


def get_palette(key: Optional[str]) -> Palette:
    return PALETTES.get(key or DEFAULT_PALETTE, PALETTES[DEFAULT_PALETTE])


# ---------------------------------------------------------------------------
# Page geometry — minimal template
# ---------------------------------------------------------------------------

_PAGE_W, _PAGE_H = A4
_MARGIN = 14 * mm

# Minimal layout
_MIN_SIDEBAR_W = 65 * mm
_MIN_GUTTER = 8 * mm
_MIN_SIDEBAR_PAD = 10 * mm
_MIN_MAIN_X = _MIN_SIDEBAR_W + _MIN_GUTTER
_MIN_MAIN_W = _PAGE_W - _MIN_MAIN_X - _MARGIN
_MIN_MAIN_H = _PAGE_H - 2 * _MARGIN
_MIN_MAIN_Y = _MARGIN

# Detailed layout — slightly wider sidebar to fit the photo + sections
_DET_SIDEBAR_W = 70 * mm
_DET_GUTTER = 6 * mm
_DET_SIDEBAR_PAD = 9 * mm
_DET_MAIN_X = _DET_SIDEBAR_W + _DET_GUTTER
_DET_MAIN_W = _PAGE_W - _DET_MAIN_X - _MARGIN
_DET_MAIN_H = _PAGE_H - 2 * _MARGIN
_DET_MAIN_Y = _MARGIN


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _esc(value: Optional[str]) -> str:
    if value is None:
        return ""
    return html.escape(str(value), quote=False)


def _join_contact(parts: Iterable[Optional[str]]) -> list[str]:
    return [str(p) for p in parts if p]


def _wrap_paragraph(text: str, style: ParagraphStyle, max_w: float, canvas, x: float, y_top: float) -> float:
    """Render a Paragraph anchored at top-left (x, y_top). Returns new y."""
    para = Paragraph(text, style)
    _w, h = para.wrap(max_w, _PAGE_H)
    para.drawOn(canvas, x, y_top - h)
    return y_top - h


# ---------------------------------------------------------------------------
# Minimal template — preserved from v1
# ---------------------------------------------------------------------------

def _draw_sidebar_minimal(canvas, palette: Palette, user: dict, lang: str) -> None:
    canvas.saveState()
    canvas.setFillColor(palette.sidebar_bg)
    canvas.rect(0, 0, _MIN_SIDEBAR_W, _PAGE_H, fill=1, stroke=0)

    inner_x = _MIN_SIDEBAR_PAD
    inner_w = _MIN_SIDEBAR_W - 2 * _MIN_SIDEBAR_PAD
    y = _PAGE_H - _MIN_SIDEBAR_PAD

    name_style = ParagraphStyle("sb_name", fontName=_FONT_BOLD, fontSize=20, leading=23,
                                textColor=palette.sidebar_fg, alignment=TA_LEFT)
    body_style = ParagraphStyle("sb_body", fontName=_FONT_REGULAR, fontSize=9, leading=12.5,
                                textColor=palette.sidebar_muted, spaceAfter=2)
    section_style = ParagraphStyle("sb_section", fontName=_FONT_BOLD, fontSize=11, leading=14,
                                   textColor=palette.sidebar_fg, spaceBefore=10, spaceAfter=4)

    y = _wrap_paragraph(_esc(user.get("full_name") or " "), name_style, inner_w, canvas, inner_x, y) - 8
    canvas.setStrokeColor(palette.sidebar_muted)
    canvas.setLineWidth(0.6)
    canvas.line(inner_x, y, inner_x + inner_w, y)
    y -= 10

    contact_lines = _join_contact([user.get("email"), user.get("location"),
                                   user.get("linkedin"), user.get("github")])
    for line in contact_lines:
        y = _wrap_paragraph(_esc(line), body_style, inner_w, canvas, inner_x, y) - 1
    if contact_lines:
        y -= 4

    def _sb_section(heading_key: str, value: Optional[str], y: float) -> float:
        if not value or not value.strip():
            return y
        y -= 6
        y = _wrap_paragraph(_esc(t(heading_key, lang)), section_style, inner_w, canvas, inner_x, y)
        canvas.setStrokeColor(palette.sidebar_muted)
        canvas.setLineWidth(0.4)
        canvas.line(inner_x, y - 2, inner_x + inner_w * 0.4, y - 2)
        y -= 6
        y = _wrap_paragraph(_esc(value), body_style, inner_w, canvas, inner_x, y)
        return y

    y = _sb_section("pdf_heading_tech_skills", user.get("technical_skills"), y)
    y = _sb_section("pdf_heading_soft_skills", user.get("soft_skills"), y)
    y = _sb_section("pdf_heading_languages", user.get("spoken_languages"), y)

    canvas.restoreState()


def _main_styles_minimal(palette: Palette) -> dict[str, ParagraphStyle]:
    return {
        "h2": ParagraphStyle("h2", fontName=_FONT_BOLD, fontSize=13, leading=16,
                             spaceBefore=2, spaceAfter=6, textColor=palette.accent),
        "h2_first": ParagraphStyle("h2_first", fontName=_FONT_BOLD, fontSize=13, leading=16,
                                   spaceBefore=0, spaceAfter=6, textColor=palette.accent),
        "entry_title": ParagraphStyle("entry_title", fontName=_FONT_BOLD, fontSize=11, leading=14,
                                      spaceAfter=1, textColor=palette.body_fg),
        "entry_period": ParagraphStyle("entry_period", fontName=_FONT_ITALIC, fontSize=9.5,
                                       leading=12, textColor=HexColor("#888888"), spaceAfter=3),
        "entry_body": ParagraphStyle("entry_body", fontName=_FONT_REGULAR, fontSize=10,
                                     leading=13.5, spaceAfter=8, textColor=palette.body_fg),
    }


def _main_story_minimal(work: list[dict], education: list[dict], palette: Palette, lang: str) -> list:
    styles = _main_styles_minimal(palette)
    story: list = []
    if work:
        story.append(Paragraph(_esc(t("pdf_heading_work", lang)), styles["h2_first"]))
        for e in work:
            pos, comp = e.get("position") or "", e.get("company") or ""
            title = f"{_esc(pos)} — {_esc(comp)}" if (pos and comp) else _esc(pos or comp)
            if title:
                story.append(Paragraph(title, styles["entry_title"]))
            if e.get("period"):
                story.append(Paragraph(_esc(e["period"]), styles["entry_period"]))
            if e.get("description"):
                story.append(Paragraph(_esc(e["description"]), styles["entry_body"]))
            else:
                story.append(Spacer(1, 4))
    if education:
        h = "h2" if work else "h2_first"
        story.append(Paragraph(_esc(t("pdf_heading_education", lang)), styles[h]))
        for e in education:
            deg, inst = e.get("degree") or "", e.get("institution") or ""
            title = f"{_esc(deg)}, {_esc(inst)}" if (deg and inst) else _esc(deg or inst)
            if title:
                story.append(Paragraph(title, styles["entry_title"]))
            if e.get("period"):
                story.append(Paragraph(_esc(e["period"]), styles["entry_period"]))
            story.append(Spacer(1, 4))
    return story


def _render_minimal(user: dict, work: list[dict], education: list[dict],
                    lang: str, palette: Palette) -> bytes:
    buffer = io.BytesIO()
    frame = Frame(_MIN_MAIN_X, _MIN_MAIN_Y, _MIN_MAIN_W, _MIN_MAIN_H, id="main",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, showBoundary=0)
    pt = PageTemplate(id="cv", frames=[frame],
                      onPage=lambda c, _d: _draw_sidebar_minimal(c, palette, user, lang),
                      pagesize=A4)
    doc = BaseDocTemplate(buffer, pagesize=A4, leftMargin=_MIN_MAIN_X, rightMargin=_MARGIN,
                          topMargin=_MARGIN, bottomMargin=_MARGIN,
                          title=(user.get("full_name") or "CV"), pageTemplates=[pt])
    story = _main_story_minimal(work, education, palette, lang) or [Spacer(1, 1)]
    doc.build(story)
    return buffer.getvalue()


# ---------------------------------------------------------------------------
# Detailed template — richer two-column layout
# ---------------------------------------------------------------------------

_LANG_LEVEL_FILL = {
    "Native": 5, "C2": 5, "C1": 4, "B2": 4, "B1": 3, "A2": 2, "A1": 1,
}


def _draw_photo_circle(canvas, palette: Palette, photo_path: Optional[str],
                       cx: float, cy: float, r: float) -> None:
    """Draw the photo clipped to a circle, or a plain placeholder circle.

    Uses `canvas.clipPath` so the image is masked. If `photo_path` is missing
    or unreadable, falls back to a muted-tone filled circle.
    """
    canvas.saveState()
    if photo_path and os.path.exists(photo_path):
        try:
            p = canvas.beginPath()
            p.circle(cx, cy, r)
            canvas.clipPath(p, stroke=0, fill=0)
            canvas.drawImage(
                photo_path, cx - r, cy - r, width=2 * r, height=2 * r,
                preserveAspectRatio=True, anchor="c", mask="auto",
            )
            canvas.restoreState()
            # Subtle border ring drawn outside the clip
            canvas.saveState()
            canvas.setStrokeColor(palette.sidebar_muted)
            canvas.setLineWidth(1.2)
            canvas.circle(cx, cy, r, stroke=1, fill=0)
            canvas.restoreState()
            return
        except Exception:
            canvas.restoreState()
            canvas.saveState()
    # Placeholder circle
    canvas.setFillColor(palette.sidebar_muted)
    canvas.circle(cx, cy, r, stroke=0, fill=1)
    canvas.restoreState()


def _draw_proficiency_bar(canvas, palette: Palette, level: Optional[str],
                          x: float, y: float, width: float, height: float,
                          segments: int = 5) -> None:
    """Draw a segmented bar showing language proficiency."""
    filled = _LANG_LEVEL_FILL.get(level or "", 0)
    gap = 1.5
    seg_w = (width - gap * (segments - 1)) / segments
    for i in range(segments):
        x0 = x + i * (seg_w + gap)
        if i < filled:
            canvas.setFillColor(palette.sidebar_fg)
        else:
            canvas.setFillColor(palette.sidebar_muted)
            canvas.setFillColorRGB(*palette.sidebar_muted.rgb(), alpha=0.35)
        canvas.rect(x0, y, seg_w, height, stroke=0, fill=1)


def _draw_sidebar_detailed(canvas, palette: Palette, user: dict,
                           languages: list[dict], lang: str) -> None:
    """Paint the rich sidebar: photo, CONTACT, LINKS, PERSONAL INFO, LANGUAGES, SOFT SKILLS."""
    canvas.saveState()
    canvas.setFillColor(palette.sidebar_bg)
    canvas.rect(0, 0, _DET_SIDEBAR_W, _PAGE_H, fill=1, stroke=0)

    inner_x = _DET_SIDEBAR_PAD
    inner_w = _DET_SIDEBAR_W - 2 * _DET_SIDEBAR_PAD

    # --- 1. Photo circle (top-centered) ---
    photo_r = 28 * mm / 2 + 2  # ~16pt radius
    photo_cx = _DET_SIDEBAR_W / 2
    photo_cy = _PAGE_H - _DET_SIDEBAR_PAD - photo_r
    _draw_photo_circle(canvas, palette, user.get("photo_path"), photo_cx, photo_cy, photo_r)

    y = photo_cy - photo_r - 12

    # --- Styles ---
    section_style = ParagraphStyle(
        "det_section", fontName=_FONT_BOLD, fontSize=10, leading=12,
        textColor=palette.sidebar_fg, spaceAfter=4,
    )
    label_style = ParagraphStyle(
        "det_label", fontName=_FONT_BOLD, fontSize=8, leading=10,
        textColor=palette.sidebar_fg, spaceAfter=0,
    )
    body_style = ParagraphStyle(
        "det_body", fontName=_FONT_REGULAR, fontSize=8.5, leading=11,
        textColor=palette.sidebar_muted, spaceAfter=2,
    )
    bullet_style = ParagraphStyle(
        "det_bullet", fontName=_FONT_REGULAR, fontSize=8.5, leading=11.5,
        textColor=palette.sidebar_muted, spaceAfter=1, leftIndent=10, bulletIndent=2,
    )

    def _heading(text_key: str, y: float) -> float:
        # SECTION heading (uppercased) with thin underline rule
        heading = _esc(t(text_key, lang)).upper()
        y -= 4
        y = _wrap_paragraph(heading, section_style, inner_w, canvas, inner_x, y)
        canvas.setStrokeColor(palette.sidebar_muted)
        canvas.setLineWidth(0.4)
        canvas.line(inner_x, y - 2, inner_x + inner_w, y - 2)
        y -= 6
        return y

    # --- 2. CONTACT ---
    contact_lines = _join_contact([user.get("email"), user.get("phone"), user.get("location")])
    if contact_lines:
        y = _heading("pdf_heading_contact", y)
        for line in contact_lines:
            y = _wrap_paragraph(_esc(line), body_style, inner_w, canvas, inner_x, y) - 1
        y -= 4

    # --- 3. LINKS ---
    link_lines = _join_contact([user.get("linkedin"), user.get("github")])
    if link_lines:
        y = _heading("pdf_heading_links", y)
        for line in link_lines:
            y = _wrap_paragraph(_esc(line), body_style, inner_w, canvas, inner_x, y) - 1
        y -= 4

    # --- 4. PERSONAL INFO ---
    pi_items = [
        ("pdf_label_dob", user.get("dob")),
        ("pdf_label_pob", user.get("place_of_birth")),
        ("pdf_label_nationality", user.get("nationality")),
    ]
    pi_items = [(k, v) for k, v in pi_items if v]
    if pi_items:
        y = _heading("pdf_heading_personal_info", y)
        for label_key, value in pi_items:
            y = _wrap_paragraph(_esc(t(label_key, lang)), label_style, inner_w, canvas, inner_x, y)
            y = _wrap_paragraph(_esc(value), body_style, inner_w, canvas, inner_x, y) - 2
        y -= 2

    # --- 5. LANGUAGES (with proficiency bars) ---
    if languages:
        y = _heading("pdf_heading_languages", y)
        for lg in languages:
            name = lg.get("name") or ""
            level = lg.get("level")
            line = f"{_esc(name)}" + (f"  ({_esc(level)})" if level else "")
            y = _wrap_paragraph(line, body_style, inner_w, canvas, inner_x, y)
            # bar just below the label
            bar_w = inner_w * 0.55
            _draw_proficiency_bar(canvas, palette, level, inner_x, y - 4, bar_w, 3)
            y -= 9
        y -= 4

    # --- 6. SOFT SKILLS (bullet list) ---
    soft = user.get("soft_skills") or ""
    if soft.strip():
        y = _heading("pdf_heading_soft_skills", y)
        # Split on commas or newlines
        items = [p.strip() for p in soft.replace("\n", ",").split(",") if p.strip()]
        for item in items:
            y = _wrap_paragraph(f"• {_esc(item)}", bullet_style, inner_w, canvas, inner_x, y)

    canvas.restoreState()


def _main_styles_detailed(palette: Palette) -> dict[str, ParagraphStyle]:
    return {
        "name": ParagraphStyle("d_name", fontName=_FONT_BOLD, fontSize=24, leading=27,
                               textColor=palette.body_fg, spaceAfter=0),
        "title": ParagraphStyle("d_title", fontName=_FONT_BOLD, fontSize=10.5, leading=14,
                                textColor=palette.accent, spaceAfter=6),
        "h2": ParagraphStyle("d_h2", fontName=_FONT_BOLD, fontSize=12.5, leading=15,
                             textColor=palette.accent, spaceBefore=6, spaceAfter=6),
        "body": ParagraphStyle("d_body", fontName=_FONT_REGULAR, fontSize=10, leading=14,
                               textColor=palette.body_fg, spaceAfter=4),
        "entry_title": ParagraphStyle("d_etitle", fontName=_FONT_BOLD, fontSize=10.5, leading=13,
                                      textColor=palette.body_fg, spaceAfter=1),
        "entry_meta": ParagraphStyle("d_emeta", fontName=_FONT_BOLD, fontSize=9, leading=12,
                                     textColor=HexColor("#7a7a7a"), spaceAfter=3),
        "entry_period_right": ParagraphStyle("d_eright", fontName=_FONT_REGULAR, fontSize=9.5,
                                             leading=12, textColor=HexColor("#7a7a7a"),
                                             alignment=TA_RIGHT),
        "entry_bullet": ParagraphStyle("d_ebul", fontName=_FONT_REGULAR, fontSize=10,
                                       leading=13.5, textColor=palette.body_fg, spaceAfter=2,
                                       leftIndent=12, bulletIndent=3),
    }


def _split_bullets(text: str) -> list[str]:
    """Split a free-form description on newlines (or bullet markers) into list items."""
    parts = []
    for line in text.replace("•", "\n").replace("·", "\n").split("\n"):
        s = line.strip(" -*\t")
        if s:
            parts.append(s)
    return parts or [text.strip()]


def _render_detailed(user: dict, work: list[dict], education: list[dict],
                     languages: list[dict], lang: str, palette: Palette) -> bytes:
    buffer = io.BytesIO()
    styles = _main_styles_detailed(palette)

    main_frame = Frame(_DET_MAIN_X, _DET_MAIN_Y, _DET_MAIN_W, _DET_MAIN_H, id="main",
                       leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
                       showBoundary=0)

    pt = PageTemplate(
        id="cv_detailed", frames=[main_frame],
        onPage=lambda c, _d: _draw_sidebar_detailed(c, palette, user, languages, lang),
        pagesize=A4,
    )
    doc = BaseDocTemplate(buffer, pagesize=A4, leftMargin=_DET_MAIN_X, rightMargin=_MARGIN,
                          topMargin=_MARGIN, bottomMargin=_MARGIN,
                          title=(user.get("full_name") or "CV"), pageTemplates=[pt])

    story: list = []

    # --- Name + title + divider ---
    name = (user.get("full_name") or " ").upper()
    story.append(Paragraph(_esc(name), styles["name"]))
    if user.get("job_title"):
        story.append(Paragraph(_esc(user["job_title"]).upper(), styles["title"]))
    else:
        story.append(Spacer(1, 4))

    # Thin divider rule under the header — drawn with a Paragraph backed
    # by an <para> with an underscore line. Easiest: draw a small spacer +
    # an empty paragraph with a bottom border via setting spaceAfter and
    # using a horizontal-rule-like trick. Simpler: ReportLab supports HRFlowable.
    from reportlab.platypus import HRFlowable
    story.append(HRFlowable(width="100%", thickness=0.8, color=palette.body_fg,
                            spaceBefore=2, spaceAfter=10))

    # --- PROFILE ---
    summary = user.get("profile_summary")
    if summary and summary.strip():
        story.append(Paragraph(_esc(t("pdf_heading_profile", lang)), styles["h2"]))
        story.append(Paragraph(_esc(summary), styles["body"]))
        story.append(HRFlowable(width="100%", thickness=0.4,
                                color=HexColor("#dddddd"),
                                spaceBefore=4, spaceAfter=4))

    # --- WORK EXPERIENCE ---
    if work:
        story.append(Paragraph(_esc(t("pdf_heading_work", lang)), styles["h2"]))
        for e in work:
            pos = e.get("position") or ""
            comp = e.get("company") or ""
            title = " — ".join([p for p in (pos, comp) if p])
            if title:
                story.append(Paragraph(_esc(title), styles["entry_title"]))
            if e.get("period"):
                story.append(Paragraph(_esc(e["period"]).upper(), styles["entry_meta"]))
            if e.get("description"):
                for bullet in _split_bullets(e["description"]):
                    story.append(Paragraph(f"• {_esc(bullet)}", styles["entry_bullet"]))
            story.append(Spacer(1, 6))
        story.append(HRFlowable(width="100%", thickness=0.4,
                                color=HexColor("#dddddd"), spaceBefore=2, spaceAfter=4))

    # --- EDUCATION ---
    if education:
        story.append(Paragraph(_esc(t("pdf_heading_education", lang)), styles["h2"]))
        for e in education:
            inst = e.get("institution") or ""
            deg = e.get("degree") or ""
            if inst:
                story.append(Paragraph(_esc(inst).upper(), styles["entry_title"]))
            if deg:
                story.append(Paragraph(_esc(deg), styles["body"]))
            if e.get("period"):
                story.append(Paragraph(_esc(e["period"]), styles["entry_meta"]))
            story.append(Spacer(1, 4))
        story.append(HRFlowable(width="100%", thickness=0.4,
                                color=HexColor("#dddddd"), spaceBefore=2, spaceAfter=4))

    # --- TECHNICAL SKILLS (lives in main column on this template) ---
    tech = user.get("technical_skills")
    if tech and tech.strip():
        story.append(Paragraph(_esc(t("pdf_heading_tech_skills", lang)), styles["h2"]))
        story.append(Paragraph(_esc(tech), styles["body"]))

    if not story:
        story = [Spacer(1, 1)]
    doc.build(story)
    return buffer.getvalue()


# ---------------------------------------------------------------------------
# Public builder — dispatches by template
# ---------------------------------------------------------------------------

def build_cv_pdf(
    user: dict,
    work: list[dict],
    education: list[dict],
    lang: str,
    palette_key: Optional[str] = None,
    template_key: Optional[str] = None,
    languages: Optional[list[dict]] = None,
) -> bytes:
    """Render a CV PDF. Dispatches to the chosen template implementation."""
    palette = get_palette(palette_key or user.get("cv_palette"))
    template = (template_key or user.get("cv_template") or DEFAULT_TEMPLATE)
    if template not in TEMPLATES:
        template = DEFAULT_TEMPLATE
    if template == "detailed":
        return _render_detailed(user, work, education, languages or [], lang, palette)
    return _render_minimal(user, work, education, lang, palette)
