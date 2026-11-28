from datetime import datetime, timezone
from html import escape
from typing import Any, Dict, List


def build_career_report_html(
    user_name: str,
    user_email: str,
    profile_data: Dict[str, Any],
    verified_records: List[Dict[str, Any]],
    skills: List[Dict[str, Any]],
    recommendations: List[Dict[str, Any]],
    skill_gap: Dict[str, Any] | None,
    roadmap: Dict[str, Any] | None,
    include_documents: bool = False,
    documents: List[Dict[str, Any]] | None = None,
) -> str:
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    rec_rows = "".join(
        f"""
        <div class="card">
          <h3>{escape(r['career_title'])} <span class="badge">{escape(r['pathway_type'])} · {escape(r['evidence_level'])} evidence</span></h3>
          <p>{escape(r['why_suitable'])}</p>
          <p><strong>Required Skills:</strong> {escape(', '.join(r.get('required_skills', [])))}</p>
          <p><strong>Missing / Developing Skills:</strong> {escape(', '.join(r.get('missing_skills', [])))}</p>
        </div>
        """
        for r in recommendations
    ) or "<p>No generated career recommendations yet.</p>"

    acad_rows = "".join(
        f"""
        <tr>
          <td>{escape(str(rec.get('examination_name') or rec.get('degree_title') or rec.get('certificate_name') or rec.get('document_type')))}</td>
          <td>{escape(str(rec.get('institution') or '—'))}</td>
          <td>{escape(str(rec.get('education_level') or '—'))}</td>
          <td>{escape(str(rec.get('gpa_or_cgpa') or '—'))}</td>
          <td>{escape(str(rec.get('passing_year') or '—'))}</td>
          <td>{escape(str(rec.get('data_source')))}</td>
        </tr>
        """
        for rec in verified_records
    ) or "<tr><td colspan='6'>No verified academic records added yet.</td></tr>"

    milestone_rows = ""
    if roadmap and roadmap.get("milestones"):
        milestone_rows = "".join(
            f"""
            <tr>
              <td>{m.get('order_index')}</td>
              <td>{escape(str(m.get('stage')))}</td>
              <td>{escape(str(m.get('title')))}</td>
              <td>{escape(str(m.get('estimated_effort') or '—'))}</td>
              <td>{escape(str(m.get('status')))}</td>
            </tr>
            """
            for m in roadmap["milestones"]
        )

    doc_section = ""
    if include_documents and documents is not None:
        doc_items = "".join(
            f"<li>{escape(d['original_filename'])} ({escape(d['status'])})</li>" for d in documents
        ) or "<li>No documents uploaded.</li>"
        doc_section = f"<section><h2>Uploaded Documents Summary (Included by Student Choice)</h2><ul>{doc_items}</ul></section>"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Career Guidance Report — {escape(user_name)}</title>
  <style>
    body {{ font-family: system-ui, -apple-system, sans-serif; color: #0f172a; max-width: 920px; margin: 32px auto; padding: 0 20px; line-height: 1.55; }}
    h1, h2, h3 {{ color: #0f172a; }}
    h1 {{ border-bottom: 2px solid #e2e8f0; padding-bottom: 10px; }}
    h2 {{ margin-top: 28px; font-size: 1.15rem; border-left: 4px solid #0f766e; padding-left: 10px; }}
    .meta {{ color: #475569; font-size: 0.9rem; margin-bottom: 24px; }}
    .notice {{ background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 8px; padding: 12px 16px; font-size: 0.9rem; color: #334155; }}
    .card {{ border: 1px solid #e2e8f0; border-radius: 8px; padding: 14px 16px; margin-bottom: 12px; }}
    .badge {{ font-size: 0.75rem; background: #e2e8f0; padding: 2px 8px; border-radius: 999px; font-weight: 500; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 0.9rem; }}
    th, td {{ border: 1px solid #e2e8f0; padding: 8px 10px; text-align: left; }}
    th {{ background: #f1f5f9; }}
  </style>
</head>
<body>
  <h1>PathFinder BD — Personalized Career Guidance Report</h1>
  <div class="meta">
    <strong>Student:</strong> {escape(user_name)} ({escape(user_email)})<br/>
    <strong>Target Career:</strong> {escape(str(profile_data.get('target_career_title') or 'Not selected yet'))}<br/>
    <strong>Generated:</strong> {generated_at}
  </div>

  <div class="notice">
    <strong>Guidance & Evidence Notice:</strong> This report combines student-confirmed academic records and AI-assisted guidance. It does not guarantee admission, scholarships, or employment outcomes.
  </div>

  <section>
    <h2>Verified Academic Profile</h2>
    <p>
      <strong>Education Level:</strong> {escape(str(profile_data.get('current_education_level') or 'Not set'))} |
      <strong>Board / Institution:</strong> {escape(str(profile_data.get('board_or_institution') or 'Not set'))} |
      <strong>Group / Subject:</strong> {escape(str(profile_data.get('academic_group_or_subject') or 'Not set'))}
    </p>
    <table>
      <thead>
        <tr><th>Qualification</th><th>Institution</th><th>Level</th><th>GPA/CGPA</th><th>Year</th><th>Source</th></tr>
      </thead>
      <tbody>{acad_rows}</tbody>
    </table>
  </section>

  <section>
    <h2>Confirmed & Tracked Skills</h2>
    <p>{escape(', '.join(f"{s['skill_name']} ({s['status']})" for s in skills) or 'No skills tracked yet.')}</p>
  </section>

  <section>
    <h2>Career Recommendations</h2>
    {rec_rows}
  </section>

  <section>
    <h2>Skill-Gap Summary</h2>
    {f"<p><strong>Target:</strong> {escape(skill_gap['career_title'])}</p><p>{escape(skill_gap['methodology_explanation'])}</p><p><strong>Priorities:</strong> {escape(', '.join(skill_gap.get('learning_priorities', [])))}</p>" if skill_gap else "<p>No skill-gap analysis generated yet.</p>"}
  </section>

  <section>
    <h2>Personalized Career Roadmap</h2>
    {f"<p><strong>{escape(roadmap['career_title'])}</strong> — {escape(roadmap['summary'])}</p><table><thead><tr><th>#</th><th>Stage</th><th>Milestone</th><th>Effort</th><th>Status</th></tr></thead><tbody>{milestone_rows}</tbody></table>" if roadmap else "<p>No career roadmap generated yet.</p>"}
  </section>

  {doc_section}
</body>
</html>"""
