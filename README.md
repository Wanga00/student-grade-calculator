# Student Grade Calculator

An educational Python object-oriented console application built for **Unit 5: Developing Software Solutions Using Object-Oriented Programming**.

The project demonstrates four classes, each with a distinct responsibility:
- `Student`: validates and stores student IDs, names and marks.
- `GradeCalculator`: calculates averages, letter grades and pass/fail outcomes.
- `Gradebook`: manages student records and JSON file storage.
- `Report`: produces formatted reports and class summaries.

It uses only Python's standard library (Python 3.10 or newer). The example students are fictional. Grade thresholds are illustrative, not official institutional rules.

## Run the program

From this repository's root directory, in VS Code Terminal or another terminal:

```powershell
py -3 src/student_grade_calculator.py --load data/sample_students.json --report
```

If the `py` launcher is not available, replace `py -3` with `python`.

To explore the interactive menu, run:

```powershell
py -3 src/student_grade_calculator.py
```

## Automated tests

```powershell
py -3 -m unittest discover -s tests -v
```

All 24 test cases passed in the prepared environment. This does not substitute for independent user acceptance testing in a deployed environment.

## Assessed functionality

- Accept 1 to 5 marks per student, within 0–100
- Reject invalid input and duplicate student IDs
- Calculate class and individual averages
- Apply A–F grade bands and pass/fail thresholds
- Save and reload student data using JSON
- Produce a readable text report

## Business objective evaluation

On the fictional three-student sample, the program automatically calculated three individual averages and grade outcomes plus one class average. The 24 passing automated tests support calculation consistency and error handling for the tested scenarios. Because no manual-processing time study or human-error baseline was collected, **no quantified reduction in processing time or manual errors is claimed**. The application replaces manual arithmetic steps in this demonstration and produces repeatable results.

## Repository contents

```text
src/student_grade_calculator.py       complete runnable source code
data/sample_students.json             fictional sample data
tests/test_student_grade_calculator.py automated tests
```
