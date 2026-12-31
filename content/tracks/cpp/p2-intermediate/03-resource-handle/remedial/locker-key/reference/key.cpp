#include "key.hpp"

#include <utility>

namespace dojo {

Key::Key() : number_(lockers::take()) {}

Key::~Key() {
    if (number_ != kNone) {
        lockers::give_back(number_);
    }
}

Key::Key(Key&& other) noexcept : number_(other.release()) {}

Key& Key::operator=(Key&& other) noexcept {
    if (this != &other) {
        if (number_ != kNone) {
            lockers::give_back(number_);
        }
        number_ = other.release();
    }
    return *this;
}

int Key::release() noexcept {
    return std::exchange(number_, kNone);
}

void LampDeleter::operator()(lamp* l) const noexcept {
    lamp_free(l);
}

Lamp make_lamp(int watts) {
    return Lamp(lamp_new(watts));
}

Lamp brighter(Lamp a, Lamp b) {
    if (!a || (b && lamp_watts(b.get()) > lamp_watts(a.get()))) {
        return b;
    }
    return a;
}

}  // namespace dojo
