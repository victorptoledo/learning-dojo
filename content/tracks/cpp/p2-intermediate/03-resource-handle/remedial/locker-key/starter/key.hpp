#pragma once

#include <memory>

#include "lockers.hpp"

namespace dojo {

// Owns one locker number, or nothing.
class Key {
public:
    static constexpr int kNone = 0;

    Key();
    ~Key();

    Key(const Key&) = delete;
    Key& operator=(const Key&) = delete;

    Key(Key&& other) noexcept;
    Key& operator=(Key&& other) noexcept;

    int number() const noexcept { return number_; }

    // Returns the number and becomes empty; the caller must give the number back.
    int release() noexcept;

private:
    int number_ = kNone;
};

struct LampDeleter {
    void operator()(lamp* l) const noexcept;
};
using Lamp = std::unique_ptr<lamp, LampDeleter>;

Lamp make_lamp(int watts);

// The lamp with more watts, a on a tie. A null lamp loses against any lamp.
Lamp brighter(Lamp a, Lamp b);

}  // namespace dojo
