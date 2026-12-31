#include "garage.hpp"

#include <algorithm>
#include <cctype>

namespace dojo {

namespace {
constexpr int kStepMinutes = 30;
constexpr int kStepCents = 50;
}  // namespace

std::optional<std::string> clean_plate(std::string_view text) {
    std::string plate;
    for (const char c : text) {
        const auto letter = static_cast<unsigned char>(c);
        if (std::isalnum(letter) != 0) {
            plate += static_cast<char>(std::toupper(letter));
        } else if (c != ' ' && c != '-') {
            return std::nullopt;
        }
    }
    if (plate.size() < 2 || plate.size() > 8) {
        return std::nullopt;
    }
    return plate;
}

Garage::Garage(int capacity) : capacity_(std::max(capacity, 0)) {}

bool Garage::enter(std::string_view plate, int minute) {
    const auto clean = clean_plate(plate);
    if (!clean || minute < 0 || free_places() == 0) {
        return false;
    }
    return entered_.emplace(*clean, minute).second;  // false when the car is already inside
}

std::optional<int> Garage::leave(std::string_view plate, int minute) {
    const auto clean = clean_plate(plate);
    if (!clean) {
        return std::nullopt;
    }
    const auto car = entered_.find(*clean);
    if (car == entered_.end() || minute < car->second) {
        return std::nullopt;
    }
    const int stayed = minute - car->second;
    const int steps = stayed / kStepMinutes + (stayed % kStepMinutes == 0 ? 0 : 1);
    entered_.erase(car);
    return steps * kStepCents;
}

bool Garage::contains(std::string_view plate) const {
    const auto clean = clean_plate(plate);
    return clean && entered_.contains(*clean);
}

int Garage::free_places() const {
    return capacity_ - static_cast<int>(entered_.size());
}

std::vector<std::string> Garage::plates() const {
    std::vector<std::string> result;
    result.reserve(entered_.size());
    for (const auto& [plate, minute] : entered_) {
        result.push_back(plate);
    }
    return result;
}

}  // namespace dojo
