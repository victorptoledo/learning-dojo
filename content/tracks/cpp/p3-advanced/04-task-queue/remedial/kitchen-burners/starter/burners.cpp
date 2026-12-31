#include "burners.hpp"

#include <stdexcept>

namespace dojo {

Burners::Burners(int count) : count_(count), free_(count) {
    throw std::logic_error("todo: write the Burners constructor");
}

void Burners::take() {
    throw std::logic_error("todo: write take");
}

bool Burners::try_take() {
    throw std::logic_error("todo: write try_take");
}

void Burners::give_back() {
    throw std::logic_error("todo: write give_back");
}

int Burners::free() const {
    throw std::logic_error("todo: write free");
}

Flame::Flame(Burners& burners) : burners_(burners) {
    throw std::logic_error("todo: write the Flame constructor");
}

Flame::~Flame() {
    // todo: give the burner back
}

std::vector<int> cook_all(Burners& burners, const std::vector<std::function<int()>>& dishes) {
    (void)burners;
    (void)dishes;
    throw std::logic_error("todo: write cook_all");
}

}  // namespace dojo
