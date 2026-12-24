"""Создание учебного занятия по его текстовому описанию."""

import json
import re
from dataclasses import dataclass
from datetime import date

FIELD = r'("(?:[^"\\\r\n]|\\["\\])*")'
DESCRIPTION = re.compile(
    r'lesson +([0-9]{4}\.[0-9]{2}\.[0-9]{2}) +' + FIELD + ' +' + FIELD
)


def split_fields(text: str) -> tuple[str, str, str]:
    match = DESCRIPTION.fullmatch(text.strip(" "))
    if match is None:
        raise ValueError("Нарушен формат описания.")
    return match.groups()


def decode_field(value: str) -> str:
    field = json.loads(value)
    if not field.strip():
        raise ValueError("Укажите аудиторию и преподавателя.")
    return field


@dataclass(frozen=True)
class Lesson:
    date: date
    room: str
    teacher: str

    @classmethod
    def from_description(cls, text: str) -> "Lesson":
        day, room, teacher = split_fields(text)
        when = date.fromisoformat(day.replace(".", "-"))
        return cls(when, decode_field(room), decode_field(teacher))

    def __str__(self) -> str:
        return (
            "Тип: учебное занятие\n"
            f"Дата: {self.date.isoformat().replace('-', '.')}\n"
            f"Аудитория: {self.room}\n"
            f"Преподаватель: {self.teacher}"
        )
