#ifndef LESSON_H
#define LESSON_H

#include <chrono>
#include <iosfwd>
#include <optional>
#include <string>

class Lesson {
 public:
  static std::optional<Lesson> fromDescription(const std::string& description);
  void print(std::ostream& output) const;

 private:
  Lesson(std::chrono::year_month_day date, std::string room, std::string teacher);

  std::chrono::year_month_day m_date;
  std::string m_room;
  std::string m_teacher;
};

#endif
