#pragma once

#include <string>
#include <vector>

namespace dojo {

// Given: do not change the hierarchy.
class Animal {
public:
    Animal() = default;
    Animal(const Animal&) = delete;
    Animal& operator=(const Animal&) = delete;
    virtual ~Animal() = default;
};
class Swimmer : public virtual Animal {};
class Flyer : public virtual Animal {};
class Penguin : public Swimmer {};
class Duck : public Swimmer, public Flyer {};

// The Flyer part of every animal that has one, in order.
std::vector<const Flyer*> flyers(const std::vector<const Animal*>& animals);

// Whether the same object is a Flyer too.
bool can_also_fly(const Swimmer& swimmer);

// "duck", "penguin", or "visitor" for any other class.
std::string badge(const Animal& animal);

}  // namespace dojo
