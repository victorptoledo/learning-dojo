#include "burners.hpp"

#include <future>
#include <stdexcept>

namespace dojo {

Burners::Burners(int count) : count_(count), free_(count) {
    if (count < 1) {
        throw std::invalid_argument("a stove needs a burner");
    }
}

void Burners::take() {
    std::unique_lock lock(mutex_);
    free_again_.wait(lock, [this] { return free_ > 0; });
    --free_;
}

bool Burners::try_take() {
    const std::scoped_lock lock(mutex_);
    if (free_ == 0) {
        return false;
    }
    --free_;
    return true;
}

void Burners::give_back() {
    {
        const std::scoped_lock lock(mutex_);
        if (free_ == count_) {
            throw std::logic_error("every burner is free already");
        }
        ++free_;
    }
    free_again_.notify_one();
}

int Burners::free() const {
    const std::scoped_lock lock(mutex_);
    return free_;
}

Flame::Flame(Burners& burners) : burners_(burners) {
    burners_.take();
}

Flame::~Flame() {
    burners_.give_back();
}

std::vector<int> cook_all(Burners& burners, const std::vector<std::function<int()>>& dishes) {
    std::vector<std::future<int>> cooking;
    cooking.reserve(dishes.size());
    for (const auto& dish : dishes) {
        cooking.push_back(std::async(std::launch::async, [&burners, &dish] {
            const Flame flame(burners);
            return dish();
        }));
    }
    std::vector<int> results;
    results.reserve(dishes.size());
    for (auto& dish : cooking) {
        // When get() throws, the destructors of the other futures wait for their threads.
        results.push_back(dish.get());
    }
    return results;
}

}  // namespace dojo
