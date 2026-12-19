#include "Lesson.h"

#include <iomanip>
#include <sstream>
#include <utility>

namespace {

struct LessonFields {
  std::string date_text;
  std::string room;
  std::string teacher;
};

bool HasDateFormat(const std::string& text) {
  return text.size() == 10 &&
         text.find_first_not_of("0123456789.") == std::string::npos &&
         text.find('.') == 4 && text.find('.', 5) == 7 &&
         text.find('.', 8) == std::string::npos;
}

std::chrono::year_month_day ToCalendarDate(const std::string& text) {
  const auto year = std::chrono::year{std::stoi(text.substr(0, 4))};
  const auto month = static_cast<unsigned>(std::stoi(text.substr(5, 2)));
  const auto day = static_cast<unsigned>(std::stoi(text.substr(8, 2)));
  return year / month / day;
}

std::optional<std::chrono::year_month_day> ParseDate(const std::string& text) {
  if (!HasDateFormat(text)) {
    return std::nullopt;
  }
  const auto date = ToCalendarDate(text);
  return date.ok() ? std::optional{date} : std::nullopt;
}

bool ReadQuotedField(std::istream& input, std::string& value) {
  if (input.peek() != ' ') {
    return false;
  }
  input >> std::ws;
  return input.peek() == '"' && static_cast<bool>(input >> std::quoted(value));
}

bool ReadLessonHeader(std::istream& input, std::string& date_text) {
  std::string type;
  return (input >> type >> date_text) && type == "lesson";
}

std::optional<LessonFields> ReadLessonFields(std::istream& input) {
  LessonFields fields;
  if (!ReadLessonHeader(input, fields.date_text) ||
      !ReadQuotedField(input, fields.room) ||
      !ReadQuotedField(input, fields.teacher)) {
    return std::nullopt;
  }
  input >> std::ws;
  return input.eof() ? std::optional{std::move(fields)} : std::nullopt;
}

std::string FormatDate(std::chrono::year_month_day date) {
  std::ostringstream result;
  result << std::setfill('0') << std::setw(4) << static_cast<int>(date.year())
         << '.' << std::setw(2) << static_cast<unsigned>(date.month())
         << '.' << std::setw(2) << static_cast<unsigned>(date.day());
  return result.str();
}

}  // namespace

Lesson::Lesson(std::chrono::year_month_day date, std::string room,
               std::string teacher)
    : date_(date), room_(std::move(room)), teacher_(std::move(teacher)) {}

std::optional<Lesson> Lesson::FromDescription(const std::string& description) {
  std::istringstream input(description);
  auto fields = ReadLessonFields(input);
  const auto date = fields ? ParseDate(fields->date_text) : std::nullopt;
  if (!date) {
    return std::nullopt;
  }
  return Lesson(*date, std::move(fields->room), std::move(fields->teacher));
}

void Lesson::Print(std::ostream& output) const {
  output << "Тип: учебное занятие\n"
         << "Дата: " << FormatDate(date_) << '\n'
         << "Аудитория: " << room_ << '\n'
         << "Преподаватель: " << teacher_ << '\n';
}
