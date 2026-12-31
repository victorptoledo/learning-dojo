#include "key.hpp"

#include <stdexcept>
#include <utility>

namespace dojo {

Key::Key() {
    throw std::logic_error("todo: write the Key constructor");
}

Key::~Key() {
    // todo: give the number back
}

Key::Key(Key&& other) noexcept {
    // todo: take the other key's number
    (void)other;
}

Key& Key::operator=(Key&& other) noexcept {
    // todo: give back your own number, then take the other's
    (void)other;
    return *this;
}

int Key::release() noexcept {
    return kNone;  // todo: write release
}

void LampDeleter::operator()(lamp* l) const noexcept {
    // todo: free the lamp
    (void)l;
}

Lamp make_lamp(int watts) {
    (void)watts;
    throw std::logic_error("todo: write make_lamp");
}

Lamp brighter(Lamp a, Lamp b) {
    (void)a;
    (void)b;
    throw std::logic_error("todo: write brighter");
}

}  // namespace dojo
