#include "theatre.hpp"

namespace dojo {

Hold::~Hold() {
    // todo: give the seats back
}

Hold::Hold(Hold&& other) noexcept : theatre_(other.theatre_), seats_(0) {
    // todo: take the other's seats
}

Hold& Hold::operator=(Hold&& other) noexcept {
    // todo: give back your own seats, then take the other's
    (void)other;
    return *this;
}

void Hold::confirm() {
    throw std::logic_error("todo: write confirm");
}

Theatre::Theatre(int seats) : available_(seats) {
    throw std::logic_error("todo: write the Theatre constructor");
}

std::expected<Hold, SeatError> Theatre::hold(int count) {
    (void)count;
    throw std::logic_error("todo: write hold");
}

}  // namespace dojo
