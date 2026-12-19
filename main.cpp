#include "Lesson.h"

#include <iostream>

int main() {
  std::string description;
  if (!std::getline(std::cin, description)) {
    std::cerr << "Входная строка отсутствует.\n";
    return 1;
  }

  const auto lesson = Lesson::fromDescription(description);
  if (!lesson) {
    std::cerr << "Некорректное описание учебного занятия.\n";
    return 1;
  }

  lesson->print(std::cout);
}
