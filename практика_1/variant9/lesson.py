"""Создание учебного занятия по его текстовому описанию."""

import json
import re
from dataclasses import dataclass
from datetime import date

FIELD = r'("(?:[^"\\\r\n]|\\["\\])*")'
DESCRIPTION = re.compile(
    r'lesson +([0-9]{4}\.[0-9]{2}\.[0-9]{2}) +' + FIELD + ' +' + FIELD
)


@dataclass(frozen=True)
class Lesson:
    date: date
    room: str
    teacher: str

    @classmethod
    def from_description(cls, text: str) -> "Lesson":
        match = DESCRIPTION.fullmatch(text.strip(" "))
        if not match:
            raise ValueError("Нарушен формат описания.")
        value, room, teacher = match.groups()
        day = date.fromisoformat(value.replace(".", "-"))
        room = json.loads(room)
        teacher = json.loads(teacher)
        if not room.strip() or not teacher.strip():
            raise ValueError("Укажите аудиторию и преподавателя.")
        return cls(day, room, teacher)

    def __str__(self) -> str:
        return (
            "Тип: учебное занятие\n"
            f"Дата: {self.date.isoformat().replace('-', '.')}\n"
            f"Аудитория: {self.room}\n"
            f"Преподаватель: {self.teacher}"
        )
