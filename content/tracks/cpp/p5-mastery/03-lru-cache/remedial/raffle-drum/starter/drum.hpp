#pragma once

#include <cstddef>
#include <functional>
#include <optional>
#include <stdexcept>
#include <unordered_map>
#include <utility>
#include <vector>

namespace dojo {

// A set of keys that can also be reached by position. Every operation takes O(1) on average.
template <typename K, typename Hash = std::hash<K>>
class RaffleDrum {
public:
    // Adds a key. False when it is there already.
    bool enter(K key) {
        (void)key;
        throw std::logic_error("todo: write enter");
    }

    // Removes a key. False when it is not there.
    bool withdraw(const K& key) {
        (void)key;
        throw std::logic_error("todo: write withdraw");
    }

    bool contains(const K& key) const {
        (void)key;
        throw std::logic_error("todo: write contains");
    }

    // The key at a position; std::out_of_range when there is none.
    const K& at(std::size_t index) const {
        (void)index;
        throw std::logic_error("todo: write at");
    }

    // Removes and returns the key at ticket % size().
    std::optional<K> draw(std::size_t ticket) {
        (void)ticket;
        throw std::logic_error("todo: write draw");
    }

    std::size_t size() const { return keys_.size(); }

private:
    std::vector<K> keys_;
    std::unordered_map<K, std::size_t, Hash> positions_;  // key -> its index in keys_
};

}  // namespace dojo
