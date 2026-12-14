import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from bullet_tools import audit_rewrite, count_characters, inspect_bullet
from job_matching import extract_job_requirements, match_resume_to_job
from resume_intelligence import analyze_resume_text, extract_sections, find_skill_evidence
from version_comparison import compare_resume_texts


class TestResumeIntelligence(unittest.TestCase):
    def setUp(self):
        self.resume = (
            "Jordan Example\n"
            "jordan@example.test | linkedin.com/in/example\n"
            "EDUCATION\nB.S. Accounting, Example University, May 2028\n"
            "EXPERIENCE\n"
            "• Reviewed 120 sample transactions and documented exceptions.\n"
            "• Prepared monthly reconciliations using Microsoft Excel.\n"
            "PROJECTS\n"
            "• Built a Python tool to validate synthetic journal entries.\n"
            "SKILLS\nExcel, Python, GAAP, audit testing, Power BI\n"
        )

    def test_extract_sections_recognizes_common_headings(self):
        sections = extract_sections(self.resume)
        self.assertIn("education", sections)
        self.assertIn("experience", sections)
        self.assertIn("projects", sections)
        self.assertIn("skills", sections)
        self.assertEqual(len(sections["experience"]), 2)

    def test_analysis_does_not_return_contact_values(self):
        result = analyze_resume_text(self.resume)
        self.assertTrue(result["contact_presence"]["email_present"])
        self.assertTrue(result["contact_presence"]["linkedin_present"])
        self.assertNotIn("jordan@example.test", str(result))

    def test_skill_evidence_redacts_contact_values(self):
        evidence = find_skill_evidence("jordan@example.test | Excel")
        self.assertNotIn("jordan@example.test", str(evidence))

    def test_phone_and_profile_urls_are_redacted(self):
        phone_evidence = find_skill_evidence("555-010-2020 | Excel")
        profile_evidence = find_skill_evidence("linkedin.com/in/jordan | Excel")
        self.assertNotIn("555-010-2020", str(phone_evidence))
        self.assertNotIn("linkedin.com/in/jordan", str(profile_evidence))

    def test_bullet_output_redacts_contact_values(self):
        result = analyze_resume_text("EXPERIENCE\n• Used Excel; contact jordan@example.test")
        self.assertNotIn("jordan@example.test", str(result))

    def test_analysis_reports_visual_layout_unassessed(self):
        result = analyze_resume_text(self.resume)
        self.assertEqual(result["visual_layout_assessment"], "not_assessed")
        self.assertTrue(any("visual layout" in item for item in result["limitations"]))

    def test_bullet_metrics_are_counted(self):
        result = analyze_resume_text(self.resume)
        self.assertEqual(result["bullet_summary"]["total"], 3)
        self.assertEqual(result["bullet_summary"]["with_numeric_or_quantified_evidence"], 1)

    def test_generic_phrases_are_flagged(self):
        result = analyze_resume_text("EXPERIENCE\n• Responsible for helping with audit work.")
        self.assertEqual(result["bullet_summary"]["with_generic_phrasing"], 1)

    def test_skills_are_matched_with_aliases(self):
        evidence = find_skill_evidence("Used Microsoft Excel and Power BI to review data.")
        self.assertIn("excel", evidence)
        self.assertIn("power-bi", evidence)

    def test_empty_resume_is_rejected(self):
        with self.assertRaises(ValueError):
            analyze_resume_text("  ")

    def test_job_requirements_are_classified(self):
        job = (
            "Audit Intern\n"
            "Required Qualifications\n"
            "- Proficiency in Excel and Power BI.\n"
            "- Understanding of GAAP.\n"
            "Preferred Qualifications\n"
            "- Python or SQL experience.\n"
            "Responsibilities\n"
            "- Perform audit testing and account reconciliations.\n"
        )
        result = extract_job_requirements(job)
        self.assertEqual(set(result["skills_by_category"]["required"]), {"excel", "power-bi", "gaap"})
        self.assertEqual(set(result["skills_by_category"]["preferred"]), {"python", "sql"})
        self.assertEqual(set(result["skills_by_category"]["responsibilities"]), {"audit", "reconciliation"})

    def test_job_match_uses_transparent_coverage_formula(self):
        job = (
            "Audit Intern\nRequired Qualifications\n"
            "- Proficiency in Excel and Power BI.\n"
            "- Understanding of GAAP.\n"
            "Preferred Qualifications\n- Python or SQL experience.\n"
        )
        resume = "SKILLS\nExcel, GAAP, Python\nEXPERIENCE\n• Used Excel for reconciliation."
        result = match_resume_to_job(resume, job)
        self.assertEqual(result["required_coverage"], 66.7)
        self.assertEqual(result["preferred_coverage"], 50.0)
        self.assertEqual(result["alignment_score"], 62.5)
        self.assertIn("not an interview probability", result["score_meaning"])

    def test_unclassified_job_description_does_not_assume_required(self):
        result = extract_job_requirements("We value Excel, Python, and communication.")
        self.assertEqual(result["counts"]["required"], 0)
        self.assertEqual(result["counts"]["unclassified"], 3)

    def test_no_match_score_when_no_classifiable_skills(self):
        result = match_resume_to_job("Education\nB.S. Accounting", "An opportunity for a motivated student.")
        self.assertIsNone(result["alignment_score"])

    def test_character_count_includes_spaces(self):
        result = count_characters("Built a Python tool", 19)
        self.assertEqual(result["characters"], 19)
        self.assertTrue(result["within_limit"])

    def test_character_count_can_exclude_bullet_marker(self):
        result = count_characters("• Built a tool", 11, exclude_bullet_marker=True)
        self.assertEqual(result["characters"], 12)

    def test_bullet_inspection_identifies_generic_language(self):
        result = inspect_bullet("Responsible for helping with audit work.")
        self.assertIn("responsible for", result["generic_phrases"])
        self.assertFalse(result["starts_with_recognized_action_verb"])

    def test_rewrite_audit_flags_new_numbers(self):
        result = audit_rewrite("Reviewed transactions.", "Reviewed 150 transactions.")
        self.assertEqual(result["new_numeric_claims"], ["150"])
        self.assertEqual(result["numeric_claim_check"], "flagged")

    def test_rewrite_audit_does_not_flag_existing_numbers(self):
        result = audit_rewrite("Reviewed 120 transactions.", "Analyzed 120 transactions.")
        self.assertEqual(result["new_numeric_claims"], [])
        self.assertEqual(result["numeric_claim_check"], "no_new_numeric_claims_detected")

    def test_rewrite_audit_flags_removed_numbers(self):
        result = audit_rewrite("Reviewed 120 transactions.", "Reviewed transactions.")
        self.assertEqual(result["removed_numeric_claims"], ["120"])

    def test_version_comparison_reports_added_and_removed_bullets(self):
        before = "EDUCATION\nB.S. Accounting\nEXPERIENCE\n• Reviewed transactions.\nSKILLS\nExcel"
        after = "EDUCATION\nB.S. Accounting\nEXPERIENCE\n• Built a Python tool.\nSKILLS\nExcel, Python"
        result = compare_resume_texts(before, after)
        self.assertEqual(result["changes"]["skills_added"], ["python"])
        self.assertEqual(len(result["changes"]["added_bullets"]), 1)
        self.assertEqual(len(result["changes"]["removed_bullets"]), 1)
        self.assertFalse(result["same_text"])

    def test_version_comparison_redacts_contact_details(self):
        before = "EXPERIENCE\n• Used Excel."
        after = "EXPERIENCE\n• Used Excel; contact jordan@example.test"
        result = compare_resume_texts(before, after)
        self.assertNotIn("jordan@example.test", str(result))
        self.assertIn("[email redacted]", str(result))

    def test_no_automatic_quality_score_for_bullets(self):
        result = inspect_bullet("Prepared accurate reconciliations.")
        self.assertNotIn("score", result)
        self.assertIn("does not need a number", result["note"])


if __name__ == "__main__":
    unittest.main()
