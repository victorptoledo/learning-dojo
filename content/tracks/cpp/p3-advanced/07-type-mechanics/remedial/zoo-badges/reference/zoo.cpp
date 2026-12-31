#include "zoo.hpp"

#include <typeinfo>

namespace dojo {

std::vector<const Flyer*> flyers(const std::vector<const Animal*>& animals) {
    std::vector<const Flyer*> result;
    for (const Animal* animal : animals) {
        // dynamic_cast of a null pointer is a null pointer.
        if (const auto* flyer = dynamic_cast<const Flyer*>(animal)) {
            result.push_back(flyer);
        }
    }
    return result;
}

bool can_also_fly(const Swimmer& swimmer) {
    return dynamic_cast<const Flyer*>(&swimmer) != nullptr;
}

std::string badge(const Animal& animal) {
    if (typeid(animal) == typeid(Duck)) {
        return "duck";
    }
    if (typeid(animal) == typeid(Penguin)) {
        return "penguin";
    }
    return "visitor";
}

}  // namespace dojo
