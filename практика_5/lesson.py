"""Модель и разбор описания учебного занятия."""

import re
from dataclasses import dataclass
from datetime import date


class DescriptionError(ValueError):
    """Ошибка во входных данных занятия."""


@dataclass(frozen=True)
class Lesson:
    """Неизменяемая запись о занятии с календарной датой."""

    date: date
    room: str
    teacher: str


class DateParser:
    """Проверка формата и календарной даты."""

    _pattern = re.compile(r"[0-9]{4}\.[0-9]{2}\.[0-9]{2}")

    @staticmethod
    def parse(value: str) -> date:
        """Преобразовать гггг.мм.дд в дату или вызвать DescriptionError."""
        if not DateParser._pattern.fullmatch(value):
            raise DescriptionError("Ожидается дата в формате гггг.мм.дд.")
        try:
            return date.fromisoformat(value.replace(".", "-"))
        except ValueError as error:
            raise DescriptionError("Такой даты в календаре нет.") from error


class LessonParser:
    """Разбор одной записи без переводов строк внутри полей."""

    _field = r'"((?:[^"\\\r\n\v\f\x1c-\x1e\x85\u2028\u2029]|\\["\\])*)"'
    _pattern = re.compile(r'([^ ]+) +([^ ]+) +' + _field + ' +' + _field)

    def __init__(self, dates: DateParser):
        self._dates = dates

    def parse(self, line: str) -> Lesson:
        """Создать Lesson либо сообщить причину отказа через DescriptionError."""
        match = self._pattern.fullmatch(line.strip(" "))
        if not match:
            raise DescriptionError(
                'Формат ввода: lesson гггг.мм.дд "Аудитория" "Преподаватель".'
            )
        kind, value, room, teacher = match.groups()
        if kind != "lesson":
            raise DescriptionError("Ожидается тип объекта lesson.")
        return Lesson(self._dates.parse(value), self._text(room), self._text(teacher))

    @staticmethod
    def _text(value: str) -> str:
        if not value.strip():
            raise DescriptionError("Укажите аудиторию и преподавателя.")
        if "\\" not in value:
            return value
        return re.sub(r'\\(["\\])', r'\1', value)
