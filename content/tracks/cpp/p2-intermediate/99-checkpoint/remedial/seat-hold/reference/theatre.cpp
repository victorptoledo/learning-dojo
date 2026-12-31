#include "theatre.hpp"

namespace dojo {

void Hold::give_back() noexcept {
    theatre_->available_ += std::exchange(seats_, 0);
}

Hold::~Hold() {
    give_back();
}

Hold::Hold(Hold&& other) noexcept
    : theatre_(other.theatre_), seats_(std::exchange(other.seats_, 0)) {}

Hold& Hold::operator=(Hold&& other) noexcept {
    if (this != &other) {
        give_back();
        theatre_ = other.theatre_;
        seats_ = std::exchange(other.seats_, 0);
    }
    return *this;
}

void Hold::confirm() {
    if (seats_ == 0) {
        throw std::logic_error("this hold has no seats");
    }
    theatre_->sold_ += std::exchange(seats_, 0);
}

Theatre::Theatre(int seats) : available_(seats) {
    if (seats < 0) {
        throw std::invalid_argument("a theatre cannot have negative seats");
    }
}

std::expected<Hold, SeatError> Theatre::hold(int count) {
    if (count < 1) {
        return std::unexpected(SeatError::BadCount);
    }
    if (count > available_) {
        return std::unexpected(SeatError::SoldOut);
    }
    available_ -= count;
    return Hold(*this, count);
}

}  // namespace dojo
