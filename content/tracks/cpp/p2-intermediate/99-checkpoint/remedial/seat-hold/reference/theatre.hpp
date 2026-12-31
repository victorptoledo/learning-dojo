#pragma once

#include <concepts>
#include <expected>
#include <stdexcept>
#include <utility>
#include <vector>

namespace dojo {

enum class SeatError { BadCount, SoldOut };

class Theatre;

// Some seats that a theatre keeps for somebody. The destructor gives them back.
class Hold {
public:
    ~Hold();

    Hold(const Hold&) = delete;
    Hold& operator=(const Hold&) = delete;
    Hold(Hold&& other) noexcept;
    Hold& operator=(Hold&& other) noexcept;

    int seats() const noexcept { return seats_; }

    // Sells the seats. std::logic_error when the hold is empty.
    void confirm();

private:
    friend class Theatre;
    Hold(Theatre& theatre, int seats) noexcept : theatre_(&theatre), seats_(seats) {}

    void give_back() noexcept;

    Theatre* theatre_;
    int seats_;
};

// The seats of one show. It must outlive its holds, so it cannot be copied or moved.
class Theatre {
public:
    explicit Theatre(int seats);

    Theatre(const Theatre&) = delete;
    Theatre& operator=(const Theatre&) = delete;

    std::expected<Hold, SeatError> hold(int count);

    int available() const noexcept { return available_; }
    int sold() const noexcept { return sold_; }

private:
    friend class Hold;

    int available_ = 0;
    int sold_ = 0;
};

// The values of the results that have one, in order.
template <std::movable T, typename E>
std::vector<T> successes(std::vector<std::expected<T, E>> results) {
    std::vector<T> values;
    values.reserve(results.size());
    for (auto& result : results) {
        if (result) {
            values.push_back(*std::move(result));
        }
    }
    return values;
}

}  // namespace dojo
