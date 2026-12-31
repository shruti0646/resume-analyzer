"""Tests for the analysis logic. They need no database."""
import unittest
from datetime import date
from pathlib import Path

from analyzer.services import parser
from analyzer.services.scoring import analyze
from analyzer.services.skills import extract_skills

SAMPLES = Path(__file__).resolve().parents[2] / "samples"
TODAY = date(2026, 1, 1)


class SkillTests(unittest.TestCase):
    def test_java_is_not_found_inside_javascript(self):
        self.assertEqual(extract_skills("I write JavaScript."), {"JavaScript"})

    def test_symbols_and_aliases(self):
        found = extract_skills("Used C++, C#, Node.js and Postgres daily.")
        self.assertEqual(found, {"C++", "C#", "Node.js", "PostgreSQL", "SQL"})

    def test_verb_excel_is_not_a_skill(self):
        self.assertEqual(extract_skills("We excel at support."), set())

    def test_ambiguous_names_need_the_skills_section(self):
        self.assertEqual(extract_skills("Go to market. Plan R and D."), set())
        self.assertEqual(extract_skills("", "C, R, Go"), {"C", "R", "Go"})


class ParserTests(unittest.TestCase):
    def test_overlapping_jobs_are_counted_once(self):
        text = "Jan 2023 - Dec 2024\nJun 2024 - Dec 2024"
        self.assertEqual(parser.experience_years(text, TODAY), 2.0)

    def test_present_and_numeric_dates(self):
        self.assertEqual(parser.experience_years("08/2025 to Present", TODAY), 0.5)

    def test_required_years(self):
        self.assertEqual(parser.required_years("2-4 years of experience"), 2)
        self.assertEqual(parser.required_years("3+ yrs experience"), 3)
        self.assertIsNone(parser.required_years("Freshers welcome"))

    def test_inline_heading(self):
        self.assertEqual(parser.split_sections("Skills: Python")["skills"], "Python")

    def test_scrum_master_is_not_a_degree(self):
        self.assertEqual(parser.education_levels("Work with the Scrum Master"), [])


class ScoringTests(unittest.TestCase):
    def test_sample_pdf_end_to_end(self):
        with open(SAMPLES / "sample_resume.pdf", "rb") as handle:
            text = parser.extract_text(handle)
        job = (SAMPLES / "sample_job.txt").read_text(encoding="utf-8")
        result = analyze(text, job, today=TODAY)
        self.assertIn("Django", result["matched_skills"])
        self.assertIn("Docker", result["missing_skills"])
        self.assertEqual(result["education"], "Bachelor's")
        self.assertTrue(0 < result["score"] < 100)

    def test_unrequested_parts_are_left_out_of_the_score(self):
        result = analyze("Skills: Python", "Python", today=TODAY)
        self.assertEqual(result["score"], 100)

    def test_not_a_pdf(self):
        with self.assertRaises(parser.ResumeError):
            parser.extract_text(SAMPLES / "sample_job.txt")


if __name__ == "__main__":
    unittest.main()
