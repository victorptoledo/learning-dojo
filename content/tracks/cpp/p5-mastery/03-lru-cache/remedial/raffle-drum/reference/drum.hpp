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
        if (!positions_.try_emplace(key, keys_.size()).second) {
            return false;
        }
        keys_.push_back(std::move(key));
        return true;
    }

    // Removes a key. False when it is not there.
    bool withdraw(const K& key) {
        const auto found = positions_.find(key);
        if (found == positions_.end()) {
            return false;
        }
        const std::size_t hole = found->second;
        positions_.erase(found);
        // From here on, key may be a reference to the place that changes.
        if (hole + 1 != keys_.size()) {
            keys_[hole] = std::move(keys_.back());
            positions_.find(keys_[hole])->second = hole;
        }
        keys_.pop_back();
        return true;
    }

    bool contains(const K& key) const { return positions_.contains(key); }

    // The key at a position; std::out_of_range when there is none.
    const K& at(std::size_t index) const { return keys_.at(index); }

    // Removes and returns the key at ticket % size().
    std::optional<K> draw(std::size_t ticket) {
        if (keys_.empty()) {
            return std::nullopt;
        }
        K winner = keys_[ticket % keys_.size()];
        withdraw(winner);
        return winner;
    }

    std::size_t size() const { return keys_.size(); }

private:
    std::vector<K> keys_;
    std::unordered_map<K, std::size_t, Hash> positions_;  // key -> its index in keys_
};

}  // namespace dojo
