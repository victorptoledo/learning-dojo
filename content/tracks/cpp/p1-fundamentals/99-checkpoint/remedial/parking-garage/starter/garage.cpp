#include "garage.hpp"

#include <stdexcept>

namespace dojo {

std::optional<std::string> clean_plate(std::string_view text) {
    (void)text;
    throw std::logic_error("todo: write clean_plate");
}

Garage::Garage(int capacity) : capacity_(capacity) {
    throw std::logic_error("todo: write the Garage constructor");
}

bool Garage::enter(std::string_view plate, int minute) {
    (void)plate;
    (void)minute;
    throw std::logic_error("todo: write enter");
}

std::optional<int> Garage::leave(std::string_view plate, int minute) {
    (void)plate;
    (void)minute;
    throw std::logic_error("todo: write leave");
}

bool Garage::contains(std::string_view plate) const {
    (void)plate;
    throw std::logic_error("todo: write contains");
}

int Garage::free_places() const {
    throw std::logic_error("todo: write free_places");
}

std::vector<std::string> Garage::plates() const {
    throw std::logic_error("todo: write plates");
}

}  // namespace dojo
