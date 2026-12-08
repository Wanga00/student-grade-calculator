"""Tests map directly to functional and nonfunctional acceptance criteria."""
import json
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from student_grade_calculator import Student, GradeCalculator, Gradebook, Report, to_mark


class StudentGradeTests(unittest.TestCase):
    def test_student_normalisation(self):
        student = Student('s001', ' Ada ', (70, '80.5'))
        self.assertEqual(student.student_id, 'S001')
        self.assertEqual(student.name, 'Ada')
        self.assertEqual(student.marks, (Decimal('70'), Decimal('80.5')))

    def test_average(self):
        self.assertEqual(GradeCalculator.average(Student('S1', 'Amina', (80, 70, 90))), 80)

    def test_grade_a_boundary(self):
        self.assertEqual(GradeCalculator.grade(Student('S1', 'Amina', (80,))), 'A')

    def test_grade_b_boundary(self):
        self.assertEqual(GradeCalculator.grade(Student('S1', 'Amina', (70,))), 'B')

    def test_grade_c_boundary(self):
        self.assertEqual(GradeCalculator.grade(Student('S1', 'Amina', (60,))), 'C')

    def test_grade_d_boundary(self):
        self.assertEqual(GradeCalculator.grade(Student('S1', 'Amina', (50,))), 'D')

    def test_grade_f_boundary(self):
        self.assertEqual(GradeCalculator.grade(Student('S1', 'Amina', ('49.9',))), 'F')

    def test_pass_boundary(self):
        self.assertEqual(GradeCalculator.status(Student('S1', 'Amina', (50,))), 'PASS')
        self.assertEqual(GradeCalculator.status(Student('S2', 'Lebo', ('49.9',))), 'FAIL')

    def test_zero_allowed(self):
        self.assertEqual(to_mark(0), 0)

    def test_hundred_allowed(self):
        self.assertEqual(to_mark(100), 100)

    def test_over_hundred_rejected(self):
        with self.assertRaises(ValueError):
            Student('S1', 'Amina', (101,))

    def test_negative_rejected(self):
        with self.assertRaises(ValueError):
            Student('S1', 'Amina', (-1,))

    def test_nonnumeric_rejected(self):
        with self.assertRaises(ValueError):
            Student('S1', 'Amina', ('abc',))

    def test_nan_and_infinity_rejected(self):
        for value in ('NaN', 'Infinity', '-Infinity'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                Student('S1', 'Amina', (value,))

    def test_empty_marks_rejected(self):
        with self.assertRaises(ValueError):
            Student('S1', 'Amina', ())

    def test_too_many_marks_rejected(self):
        with self.assertRaises(ValueError):
            Student('S1', 'Amina', (1, 2, 3, 4, 5, 6))

    def test_blank_identifier_rejected(self):
        with self.assertRaises(ValueError):
            Student(' ', 'Amina', (80,))

    def test_duplicate_student_rejected(self):
        book = Gradebook([Student('S001', 'Amina', (80,))])
        with self.assertRaises(ValueError):
            book.add(Student('s001', 'Other', (90,)))

    def test_json_roundtrip(self):
        book = Gradebook([Student('S001', 'Amina', (80, 90))])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'students.json'
            book.save(path)
            restored = Gradebook.load(path)
            self.assertEqual(restored.students, book.students)

    def test_corrupt_json_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'broken.json'
            path.write_text('{bad', encoding='utf-8')
            with self.assertRaises(ValueError):
                Gradebook.load(path)

    def test_malformed_record_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'broken.json'
            path.write_text(json.dumps({'students': [{'name': 'Missing ID'}]}), encoding='utf-8')
            with self.assertRaises(ValueError):
                Gradebook.load(path)

    def test_empty_report(self):
        self.assertIn('No students have been added.', Report.render(Gradebook()))

    def test_report_summary(self):
        book = Gradebook([Student('S1', 'Amina', (80,)), Student('S2', 'Lebo', (40,))])
        result = Report.render(book)
        self.assertIn('Total students: 2', result)
        self.assertIn('Passes: 1', result)
        self.assertIn('Class average: 60.0%', result)

    def test_cli_report_smoke(self):
        sample = ROOT / 'data' / 'sample_students.json'
        result = subprocess.run(
            [sys.executable, str(ROOT / 'src' / 'student_grade_calculator.py'), '--load', str(sample), '--report'],
            capture_output=True, text=True, check=True)
        self.assertIn('STUDENT GRADE CALCULATOR - REPORT', result.stdout)
        self.assertIn('Total students: 3', result.stdout)


if __name__ == '__main__':
    unittest.main()
