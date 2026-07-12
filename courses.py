"""Pure course data structures and parsing — no Streamlit/LLM imports.

Keeping this module dependency-free lets the parsing logic be unit tested
without a browser, an LLM, or a Streamlit runtime.
"""

import csv
import json
import logging
from dataclasses import dataclass, fields

logger = logging.getLogger(__name__)

CSV_HEADER = [
    "Course", "Course Name", "Credits", "Instructor", "Room",
    "Days", "Start Time", "End Time", "Max Enrollment", "Total Enrollment",
]


@dataclass
class Course:
    course: str = ""
    course_name: str = ""
    credits: str = ""
    instructor: str = ""
    room: str = ""
    days: str = ""
    start_time: str = ""
    end_time: str = ""
    max_enrollment: str = ""
    total_enrollment: str = ""

    def __repr__(self):
        return f"{self.course} - {self.course_name} ({self.credits} Credits) by {self.instructor}"

    @classmethod
    def from_json(cls, data: dict) -> "Course":
        return cls(
            course=data.get("Course", ""),
            course_name=data.get("Course Name", ""),
            credits=data.get("Credits", ""),
            instructor=data.get("Instructor", ""),
            room=data.get("Room", ""),
            days=data.get("Days", ""),
            start_time=data.get("Start Time", ""),
            end_time=data.get("End Time", ""),
            max_enrollment=data.get("Max Enrollment", ""),
            total_enrollment=data.get("Total Enrollment", ""),
        )

    def to_row(self) -> list:
        return [str(getattr(self, f.name)) for f in fields(self)]


class CourseNode:
    def __init__(self, course: Course):
        self.data = course
        self.next = None


class CourseLinkedList:
    """Singly linked list with a tail pointer (O(1) append)."""

    def __init__(self):
        self.head = None
        self._tail = None
        self._size = 0

    def __len__(self):
        return self._size

    def __iter__(self):
        current = self.head
        while current:
            yield current.data
            current = current.next

    def append(self, course: Course):
        node = CourseNode(course)
        if self.head is None:
            self.head = node
        else:
            self._tail.next = node
        self._tail = node
        self._size += 1

    def to_list(self):
        return [vars(course) for course in self]

    def get_course_by_index(self, index: int):
        if index < 0:
            return None
        for i, course in enumerate(self):
            if i == index:
                return vars(course)
        return None

    def to_text(self) -> str:
        """Format the list for use as LLM context."""
        return "\n".join(
            f"{c.course}: {c.course_name}\n"
            f"  • Instructor: {c.instructor}\n"
            f"  • Schedule: {c.days} {c.start_time}-{c.end_time}\n"
            f"  • Room: {c.room}\n"
            f"  • Enrollment: {c.total_enrollment}/{c.max_enrollment}"
            for c in self
        )


def extract_json_from_history(raw_list) -> list:
    """Extract JSON-array strings from the agent's extracted content."""
    json_data_list = []
    for item in raw_list or []:
        if not isinstance(item, str):
            continue
        try:
            if isinstance(json.loads(item), list):
                json_data_list.append(item)
                continue
        except json.JSONDecodeError:
            pass
        # Fall back to slicing out the outermost [...] block.
        json_start = item.find("[")
        json_end = item.rfind("]")
        if json_start != -1 and json_end > json_start:
            json_data_list.append(item[json_start:json_end + 1])
    return json_data_list


def parse_courses_to_linked_list(raw_list) -> CourseLinkedList:
    linked_list = CourseLinkedList()
    for raw_json in extract_json_from_history(raw_list):
        try:
            json_data = json.loads(raw_json)
        except json.JSONDecodeError as e:
            logger.warning("Failed to parse JSON block: %s", e)
            continue
        if not isinstance(json_data, list):
            logger.warning("Expected a JSON list of courses, got %s", type(json_data).__name__)
            continue
        for course in json_data:
            if isinstance(course, dict):
                linked_list.append(Course.from_json(course))
    return linked_list


def write_courses_to_csv(course_list: CourseLinkedList, filename="courses.csv"):
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(CSV_HEADER)
        for course in course_list:
            writer.writerow(course.to_row())
