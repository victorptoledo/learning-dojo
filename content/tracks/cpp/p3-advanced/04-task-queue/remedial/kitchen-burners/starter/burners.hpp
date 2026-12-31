#pragma once

#include <condition_variable>
#include <functional>
#include <mutex>
#include <vector>

namespace dojo {

// The burners of a stove, shared by many threads.
class Burners {
public:
    explicit Burners(int count);

    Burners(const Burners&) = delete;
    Burners& operator=(const Burners&) = delete;

    void take();
    bool try_take();
    void give_back();
    int free() const;

private:
    mutable std::mutex mutex_;  // guards free_
    std::condition_variable free_again_;
    int count_;
    int free_;
};

// Holds one burner from its constructor to its destructor.
class Flame {
public:
    explicit Flame(Burners& burners);
    ~Flame();

    Flame(const Flame&) = delete;
    Flame& operator=(const Flame&) = delete;

private:
    Burners& burners_;
};

// Runs each dish on its own thread, over a burner. The results are in the order of the dishes.
std::vector<int> cook_all(Burners& burners, const std::vector<std::function<int()>>& dishes);

}  // namespace dojo
