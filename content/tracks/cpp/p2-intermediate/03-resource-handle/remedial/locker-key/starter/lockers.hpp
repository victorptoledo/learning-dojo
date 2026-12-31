#pragma once

// Given: two old interfaces that trust the caller to clean up. Do not change this file.

namespace lockers {

// Lends the lowest free locker number, from 1.
int take();

// Takes a number back. Ends the program when that number was not lent.
void give_back(int number) noexcept;

// How many numbers are lent now.
int in_use() noexcept;

}  // namespace lockers

struct lamp;  // a C object: only lamp_new makes one, and only lamp_free releases it

lamp* lamp_new(int watts);
void lamp_free(lamp* l) noexcept;
int lamp_watts(const lamp* l) noexcept;
int lamps_alive() noexcept;
