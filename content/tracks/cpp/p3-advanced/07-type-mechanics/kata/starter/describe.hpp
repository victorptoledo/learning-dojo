#pragma once
// describe<T>() names a type in words, through class template specialisation.

#include <map>
#include <string>
#include <vector>

namespace dojo {

// The primary template: anything without a specialisation.
template <class T>
struct Describe {
    static std::string name() { return "value"; }
};

// ---- Yours: add the specialisations from README.md here ----------------------------------

template <class T>
std::string describe() {
    return Describe<T>::name();
}

}  // namespace dojo
