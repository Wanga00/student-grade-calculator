"""Unit 5 project: Student Grade Calculator (Python 3.10+).

A self-contained, object-oriented CLI with no third-party dependencies.
All sample names are fictional. Grades are illustrative, not an institution's rules.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import json
from pathlib import Path
import sys
from typing import Iterable

GRADE_THRESHOLDS = ((Decimal('80'), 'A'), (Decimal('70'), 'B'),
                    (Decimal('60'), 'C'), (Decimal('50'), 'D'),
                    (Decimal('0'), 'F'))
MIN_MARKS = 1
MAX_MARKS = 5


def to_mark(value: object) -> Decimal:
    """Validate and convert one 0..100 numerical mark to Decimal."""
    if isinstance(value, bool):
        raise ValueError('A mark must be numeric, not Boolean.')
    try:
        mark = Decimal(str(value).strip())
    except (InvalidOperation, ValueError, AttributeError) as exc:
        raise ValueError('Marks must be numbers between 0 and 100.') from exc
    if not mark.is_finite() or not Decimal('0') <= mark <= Decimal('100'):
        raise ValueError('Marks must be numbers between 0 and 100.')
    return mark


@dataclass(frozen=True)
class Student:
    """Single responsibility: identify a student and hold their marks."""
    student_id: str
    name: str
    marks: tuple[Decimal, ...]

    def __post_init__(self) -> None:
        student_id = str(self.student_id).strip()
        name = str(self.name).strip()
        if not student_id or len(student_id) > 20 or not student_id.isalnum():
            raise ValueError('Student ID must be 1-20 letters or digits.')
        if not name or len(name) > 80:
            raise ValueError('Student name must be 1-80 characters.')
        marks = tuple(to_mark(mark) for mark in self.marks)
        if not MIN_MARKS <= len(marks) <= MAX_MARKS:
            raise ValueError(f'Enter between {MIN_MARKS} and {MAX_MARKS} marks.')
        object.__setattr__(self, 'student_id', student_id.upper())
        object.__setattr__(self, 'name', name)
        object.__setattr__(self, 'marks', marks)


class GradeCalculator:
    """Single responsibility: convert numerical marks into assessed results."""

    @staticmethod
    def average(student: Student) -> Decimal:
        return sum(student.marks) / Decimal(len(student.marks))

    @staticmethod
    def grade(student: Student) -> str:
        average = GradeCalculator.average(student)
        for threshold, grade in GRADE_THRESHOLDS:
            if average >= threshold:
                return grade
        raise AssertionError('Marks validation prevents an average below zero.')

    @staticmethod
    def status(student: Student) -> str:
        return 'PASS' if GradeCalculator.average(student) >= 50 else 'FAIL'


class Gradebook:
    """Manage student objects and JSON persistence."""

    def __init__(self, students: Iterable[Student] = ()) -> None:
        self._students: dict[str, Student] = {}
        for student in students:
            self.add(student)

    def add(self, student: Student) -> None:
        if student.student_id in self._students:
            raise ValueError(f'Student ID {student.student_id} already exists.')
        self._students[student.student_id] = student

    @property
    def students(self) -> tuple[Student, ...]:
        return tuple(sorted(self._students.values(), key=lambda item: item.student_id))

    def save(self, path: str | Path) -> None:
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        payload = {'students': [
            {'student_id': student.student_id, 'name': student.name,
             'marks': [str(mark) for mark in student.marks]}
            for student in self.students
        ]}
        destination.write_text(json.dumps(payload, indent=2) + '\n', encoding='utf-8')

    @classmethod
    def load(cls, path: str | Path) -> Gradebook:
        try:
            content = json.loads(Path(path).read_text(encoding='utf-8'))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f'Unable to read valid JSON student data: {exc}') from exc
        if not isinstance(content, dict) or not isinstance(content.get('students'), list):
            raise ValueError('Expected a JSON object containing a students list.')
        book = cls()
        try:
            for entry in content['students']:
                book.add(Student(entry['student_id'], entry['name'], tuple(entry['marks'])))
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f'Invalid student record: {exc}') from exc
        return book


class Report:
    """Single responsibility: display human-readable grade results."""

    @staticmethod
    def render(book: Gradebook) -> str:
        students = book.students
        lines = ['STUDENT GRADE CALCULATOR - REPORT', '=' * 72]
        if not students:
            return '\n'.join(lines + ['No students have been added.'])
        lines.append(f'{"ID":<10} {"NAME":<20} {"AVERAGE":>10} {"GRADE":>8} {"STATUS":>8}')
        lines.append('-' * 72)
        for student in students:
            mean = GradeCalculator.average(student).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)
            lines.append(f'{student.student_id:<10} {student.name[:20]:<20} {mean:>10} '
                         f'{GradeCalculator.grade(student):>8} {GradeCalculator.status(student):>8}')
        class_average = sum((GradeCalculator.average(s) for s in students), Decimal('0')) / Decimal(len(students))
        class_average = class_average.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)
        passes = sum(GradeCalculator.status(s) == 'PASS' for s in students)
        lines.extend(['-' * 72, f'Total students: {len(students)} | Passes: {passes} | '
                      f'Class average: {class_average}%'])
        return '\n'.join(lines)


def add_interactively(book: Gradebook) -> None:
    try:
        student_id = input('Student ID (letters and numbers): ')
        name = input('Student name: ')
        marks = input('Enter 1-5 marks (0-100), separated by commas: ')
        student = Student(student_id, name, tuple(part.strip() for part in marks.split(',')))
        book.add(student)
        print(f'Added {student.student_id} successfully.')
    except ValueError as exc:
        print(f'Input error: {exc}')


def menu(initial: Gradebook | None = None) -> None:
    book = initial or Gradebook()
    while True:
        print('\nSTUDENT GRADE CALCULATOR')
        print('1. Add student  2. View report  3. Save JSON  4. Load JSON  5. Exit')
        try:
            choice = input('Choose 1-5: ').strip()
            if choice == '1':
                add_interactively(book)
            elif choice == '2':
                print('\n' + Report.render(book))
            elif choice == '3':
                path = input('Save file [students.json]: ').strip() or 'students.json'
                book.save(path)
                print(f'Saved to {path}')
            elif choice == '4':
                path = input('Load file [students.json]: ').strip() or 'students.json'
                book = Gradebook.load(path)
                print(f'Loaded {len(book.students)} student(s).')
            elif choice == '5':
                print('Goodbye.')
                return
            else:
                print('Please select a number from 1 to 5.')
        except (OSError, ValueError) as exc:
            print(f'Operation error: {exc}')
        except (EOFError, KeyboardInterrupt):
            print('\nGoodbye.')
            return


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='OOP Student Grade Calculator')
    parser.add_argument('--load', metavar='FILE', help='Load student records before starting')
    parser.add_argument('--report', action='store_true', help='Print report and exit (requires --load)')
    args = parser.parse_args(argv)
    if args.report and not args.load:
        parser.error('--report requires --load FILE')
    try:
        book = Gradebook.load(args.load) if args.load else Gradebook()
    except ValueError as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 1
    if args.report:
        print(Report.render(book))
    else:
        menu(book)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
