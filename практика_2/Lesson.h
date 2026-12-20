#ifndef PRACTICE_2_LESSON_H_
#define PRACTICE_2_LESSON_H_

#include <chrono>
#include <iosfwd>
#include <optional>
#include <string>

class Lesson {
 public:
  static std::optional<Lesson> FromDescription(const std::string& description);
  void Print(std::ostream& output) const;

 private:
  Lesson(std::chrono::year_month_day date, std::string room,
         std::string teacher);

  std::chrono::year_month_day date_;
  std::string room_;
  std::string teacher_;
};

#endif  // PRACTICE_2_LESSON_H_
