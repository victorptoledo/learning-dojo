#include "lockers.hpp"

#include <cstdio>
#include <exception>
#include <set>

// Given: do not change this file.

namespace {

std::set<int>& lent() {
    static std::set<int> numbers;
    return numbers;
}

int alive = 0;

}  // namespace

namespace lockers {

int take() {
    int number = 1;
    while (lent().contains(number)) {
        ++number;
    }
    lent().insert(number);
    return number;
}

void give_back(int number) noexcept {
    if (lent().erase(number) == 0) {
        std::fprintf(stderr, "locker %d was given back, but nobody had it\n", number);
        std::terminate();
    }
}

int in_use() noexcept {
    return static_cast<int>(lent().size());
}

}  // namespace lockers

struct lamp {
    int watts;
};

lamp* lamp_new(int watts) {
    ++alive;
    return new lamp{watts};
}

void lamp_free(lamp* l) noexcept {
    --alive;
    delete l;
}

int lamp_watts(const lamp* l) noexcept {
    return l->watts;
}

int lamps_alive() noexcept {
    return alive;
}
