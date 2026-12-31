#include "zoo.hpp"

#include <stdexcept>

namespace dojo {

std::vector<const Flyer*> flyers(const std::vector<const Animal*>& animals) {
    (void)animals;
    throw std::logic_error("todo: write flyers");
}

bool can_also_fly(const Swimmer& swimmer) {
    (void)swimmer;
    throw std::logic_error("todo: write can_also_fly");
}

std::string badge(const Animal& animal) {
    (void)animal;
    throw std::logic_error("todo: write badge");
}

}  // namespace dojo
