#include <iostream>
#include <string>

#include "Lesson.h"

namespace {

int ReportError(const char* message) {
  std::cerr << message << '\n';
  return 1;
}

}  // namespace

int main() {
  std::string description;
  if (!std::getline(std::cin, description)) {
    return ReportError("Входная строка отсутствует.");
  }
  const auto lesson = Lesson::FromDescription(description);
  if (!lesson) {
    return ReportError("Некорректное описание учебного занятия.");
  }
  lesson->Print(std::cout);
}
