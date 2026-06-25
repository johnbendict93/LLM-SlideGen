import io
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

THEMES = {
    "Midnight Green": {
        "bg": (0x0D, 0x28, 0x18),
        "title": (0xFF, 0xFF, 0xFF),
        "subtitle": (0xC0, 0xC0, 0xC0),
        "heading_bar": (0xA8, 0xD5, 0xB5),
        "bullet": (0xC0, 0xC0, 0xC0),
    }
}

def rgb(t): return RGBColor(*t)

def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_textbox(slide, x, y, w, h, text, size, color, bold=False, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.alignment = align
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = color
    return tf

def add_title_slide(prs, title, subtitle, c):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, rgb(c["bg"]))
    add_textbox(slide, 0.5, 2.5, 9, 1.5, title, 36, rgb(c["title"]), bold=True, align=PP_ALIGN.CENTER)
    add_textbox(slide, 0.5, 4.2, 9, 1.0, subtitle, 18, rgb(c["subtitle"]), align=PP_ALIGN.CENTER)

def add_content_slide(prs, heading, bullets, c):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, rgb(c["bg"]))
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(10), Inches(1.2))
    bar.fill.solid()
    bar.fill.fore_color.rgb = rgb(c["heading_bar"])
    bar.line.fill.background()
    add_textbox(slide, 0.3, 0.15, 9.4, 0.9, heading, 24, rgb(c["title"]), bold=True)
    tb = slide.shapes.add_textbox(Inches(0.5), Inches(1.4), Inches(9), Inches(5))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, bullet in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"• {bullet}"
        p.font.size = Pt(16)
        p.font.color.rgb = rgb(c["bullet"])
        p.space_after = Pt(8)

SLIDE_BUILDERS = {
    "title": lambda prs, s, c: add_title_slide(prs, s["title"], s.get("subtitle", ""), c),
    "content": lambda prs, s, c: add_content_slide(prs, s["heading"], s.get("bullets", []), c),
}

def generate_pptx(slide_data, output_path=None, theme="Midnight Green"):
    c = THEMES[theme]
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)
    for slide in slide_data:
        builder = SLIDE_BUILDERS.get(slide["type"])
        if builder:
            builder(prs, slide, c)

    if output_path:
        prs.save(output_path)
        print(f"Saved: {output_path}")
        return None

    buffer = io.BytesIO()
    prs.save(buffer)
    buffer.seek(0)
    return buffer.read()

if __name__ == "__main__":
    test_data = [
        {"type": "title", "title": "Introduction to Machine Learning", "subtitle": "LLM-SlideGen | AI-Powered Presentation Tool"},
        {"type": "content", "heading": "What is Machine Learning?", "bullets": ["A subset of Artificial Intelligence", "Learns from data without explicit programming", "Types: Supervised, Unsupervised, Reinforcement", "Applications: NLP, Vision, Recommendations"]},
        {"type": "content", "heading": "Key Algorithms", "bullets": ["Linear Regression - continuous prediction", "Decision Trees - rule-based classification", "Neural Networks - deep learning foundation", "K-Means - unsupervised clustering"]}
    ]
    generate_pptx(test_data)