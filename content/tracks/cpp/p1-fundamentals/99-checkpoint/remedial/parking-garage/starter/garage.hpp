#pragma once

#include <map>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

namespace dojo {

// The plate in upper case, without spaces and dashes; nothing when it is not a plate.
std::optional<std::string> clean_plate(std::string_view text);

// The cars inside a garage. There are never more cars than places, and never one car twice.
class Garage {
public:
    explicit Garage(int capacity);

    bool enter(std::string_view plate, int minute);
    std::optional<int> leave(std::string_view plate, int minute);

    bool contains(std::string_view plate) const;
    int free_places() const;
    std::vector<std::string> plates() const;

private:
    int capacity_ = 0;
    std::map<std::string, int> entered_;  // clean plate -> the minute it entered
};

}  // namespace dojo
