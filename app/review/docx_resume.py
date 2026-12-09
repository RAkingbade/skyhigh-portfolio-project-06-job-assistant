"""Writes the tailored resume as a plain, ATS-friendly Word document.

ATS-friendly means: one column, standard section names, real bullet points, and contact
info in the body. No tables, text boxes, images, headers, or footers, because many ATS
parsers skip or scramble those.
"""
from docx import Document
from docx.shared import Inches, Pt


def _section(doc, title):
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(title.upper())
    run.bold = True
    run.font.size = Pt(12)
    paragraph.paragraph_format.space_before = Pt(10)
    paragraph.paragraph_format.space_after = Pt(2)


def _bold_then_plain(doc, bold, plain):
    paragraph = doc.add_paragraph()
    paragraph.add_run(bold).bold = True
    paragraph.add_run(plain)
    paragraph.paragraph_format.space_after = Pt(0)


def write_resume_docx(result, resume, contact, path):
    doc = Document()
    for section in doc.sections:
        section.top_margin = section.bottom_margin = Inches(0.7)
        section.left_margin = section.right_margin = Inches(0.8)
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)

    name = doc.add_paragraph().add_run(f"{resume['name']} | {resume['credentials']}")
    name.bold = True
    name.font.size = Pt(16)
    doc.add_paragraph(" | ".join(contact.get(k) for k in ("location", "phone", "email", "linkedin", "github")
                                 if contact.get(k)))

    _section(doc, "Professional Summary")
    doc.add_paragraph(result["summary"])

    _section(doc, "Technical Skills")
    doc.add_paragraph(", ".join(result["skills"]))

    _section(doc, "Projects")
    for project in result["projects"]:
        _bold_then_plain(doc, project["name"], f" | {project['repo']}")
        for bullet in project["bullets"]:
            doc.add_paragraph(bullet["text"], style="List Bullet")

    _section(doc, "Professional Experience")
    for job in result["experience"]:
        _bold_then_plain(doc, f"{job['title']}, {job['company']}", f" | {job['location']} | {job['dates']}")
        for bullet in job["bullets"]:
            doc.add_paragraph(bullet["text"], style="List Bullet")

    _section(doc, "Education")
    for school in resume["education"]:
        doc.add_paragraph(f"{school['degree']}, {school['school']}, {school['location']} ({school['year']})")

    _section(doc, "Certifications")
    for cert in resume.get("certifications", []):
        doc.add_paragraph(cert, style="List Bullet")

    doc.save(path)
