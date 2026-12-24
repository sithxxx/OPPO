#include "Lesson.h"

#include <iomanip>
#include <sstream>
#include <utility>

namespace {

std::optional<std::chrono::year_month_day> parseDate(const std::string& text) {
  if (text.size() != 10 || text.find_first_not_of("0123456789.") != std::string::npos ||
      text.find('.', 0) != 4 || text.find('.', 5) != 7 ||
      text.find('.', 8) != std::string::npos) {
    return std::nullopt;
  }

  const auto year = std::chrono::year{std::stoi(text.substr(0, 4))};
  const auto month = std::chrono::month{
      static_cast<unsigned>(std::stoi(text.substr(5, 2)))};
  const auto day = std::chrono::day{
      static_cast<unsigned>(std::stoi(text.substr(8, 2)))};
  const auto date = year / month / day;
  if (!date.ok()) {
    return std::nullopt;
  }
  return date;
}

bool readQuotedField(std::istream& input, std::string& value) {
  if (input.peek() != ' ') {
    return false;
  }
  input >> std::ws;
  return input.peek() == '"' && static_cast<bool>(input >> std::quoted(value));
}

}

Lesson::Lesson(std::chrono::year_month_day date, std::string room, std::string teacher)
    : m_date(date), m_room(std::move(room)), m_teacher(std::move(teacher)) {}

std::optional<Lesson> Lesson::fromDescription(const std::string& description) {
  std::istringstream input(description);
  std::string type;
  std::string dateText;
  std::string room;
  std::string teacher;
  if (!(input >> type >> dateText) || type != "lesson") {
    return std::nullopt;
  }

  const auto date = parseDate(dateText);
  if (!date || !readQuotedField(input, room) || !readQuotedField(input, teacher)) {
    return std::nullopt;
  }
  input >> std::ws;
  if (!input.eof()) {
    return std::nullopt;
  }
  return Lesson(*date, std::move(room), std::move(teacher));
}

void Lesson::print(std::ostream& output) const {
  std::ostringstream date;
  date << std::setfill('0') << std::setw(4) << int(m_date.year()) << '.'
       << std::setw(2) << unsigned(m_date.month()) << '.'
       << std::setw(2) << unsigned(m_date.day());

  output << "Тип: учебное занятие\n"
         << "Дата: " << date.str() << '\n'
         << "Аудитория: " << m_room << '\n'
         << "Преподаватель: " << m_teacher << '\n';
}
