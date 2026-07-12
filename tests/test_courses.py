import csv
import json

from courses import (
    CSV_HEADER,
    Course,
    CourseLinkedList,
    extract_json_from_history,
    parse_courses_to_linked_list,
    write_courses_to_csv,
)

SAMPLE = [
    {
        "Course": "CSC 101",
        "Course Name": "Intro to CS",
        "Credits": "3",
        "Instructor": "Dr. A",
        "Room": "B-101",
        "Days": "MW",
        "Start Time": "10:00",
        "End Time": "11:15",
        "Max Enrollment": "30",
        "Total Enrollment": "25",
    },
    {
        "Course": "MTH 200",
        "Course Name": "Calculus II",
        "Credits": "4",
        "Instructor": "Dr. B",
        "Room": "C-202",
        "Days": "TR",
        "Start Time": "12:00",
        "End Time": "13:40",
        "Max Enrollment": "40",
        "Total Enrollment": "40",
    },
]


class TestLinkedList:
    def test_append_and_len(self):
        ll = CourseLinkedList()
        assert len(ll) == 0
        ll.append(Course(course="CSC 101"))
        ll.append(Course(course="MTH 200"))
        assert len(ll) == 2
        assert [c.course for c in ll] == ["CSC 101", "MTH 200"]

    def test_get_course_by_index(self):
        ll = CourseLinkedList()
        ll.append(Course(course="CSC 101"))
        assert ll.get_course_by_index(0)["course"] == "CSC 101"
        assert ll.get_course_by_index(5) is None
        assert ll.get_course_by_index(-1) is None

    def test_to_text_contains_key_fields(self):
        ll = parse_courses_to_linked_list([json.dumps(SAMPLE)])
        text = ll.to_text()
        assert "CSC 101: Intro to CS" in text
        assert "25/30" in text


class TestExtraction:
    def test_pure_json_item(self):
        raw = [json.dumps(SAMPLE)]
        assert extract_json_from_history(raw) == raw

    def test_json_embedded_in_prose(self):
        raw = [f"Here are the courses:\n{json.dumps(SAMPLE)}\nDone!"]
        extracted = extract_json_from_history(raw)
        assert len(extracted) == 1
        assert json.loads(extracted[0]) == SAMPLE

    def test_no_json_present(self):
        assert extract_json_from_history(["no brackets here"]) == []

    def test_unclosed_bracket_is_ignored(self):
        # rfind("]") == -1 used to slip through as index 0 in the old code
        assert extract_json_from_history(["only an opening [ bracket"]) == []

    def test_none_and_non_string_items(self):
        assert extract_json_from_history(None) == []
        assert extract_json_from_history([None, 42]) == []


class TestParsing:
    def test_parses_sample(self):
        ll = parse_courses_to_linked_list([json.dumps(SAMPLE)])
        assert len(ll) == 2
        assert ll.head.data.course == "CSC 101"
        assert ll.head.data.instructor == "Dr. A"

    def test_missing_fields_default_to_empty(self):
        ll = parse_courses_to_linked_list([json.dumps([{"Course": "X"}])])
        assert len(ll) == 1
        assert ll.head.data.course_name == ""

    def test_malformed_json_yields_empty_list(self):
        ll = parse_courses_to_linked_list(["[{broken"])
        assert len(ll) == 0


class TestCsv:
    def test_write_courses_to_csv(self, tmp_path):
        ll = parse_courses_to_linked_list([json.dumps(SAMPLE)])
        out = tmp_path / "courses.csv"
        write_courses_to_csv(ll, str(out))
        with open(out, newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))
        assert rows[0] == CSV_HEADER
        assert len(rows) == 3
        assert rows[1][0] == "CSC 101"
        assert rows[2][1] == "Calculus II"
