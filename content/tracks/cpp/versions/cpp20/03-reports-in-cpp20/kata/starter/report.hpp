#pragma once

#include <cstddef>
#include <cstdio>
#include <string>
#include <utility>
#include <vector>

namespace dojo {

// "1. first\n2. second\n": one line per element, numbered from 1.
std::string numbered(const std::vector<std::string>& lines);

// "key=value" for each position, as long as the shorter vector.
std::vector<std::string> pairs(const std::vector<std::string>& keys,
                               const std::vector<int>& values);

// Groups of n values in order; the last may be shorter. n == 0 throws std::invalid_argument.
std::vector<std::vector<int>> chunks(const std::vector<int>& values, std::size_t n);

// The lines that contain "ERROR".
std::vector<std::string> errors(const std::vector<std::string>& lines);

// Writes "name: count\n" for each pair, then "total: N\n".
void write_summary(std::FILE* out, const std::vector<std::pair<std::string, int>>& counts);

}  // namespace dojo
