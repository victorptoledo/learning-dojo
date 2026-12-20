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

// Full specialisations: one exact type each.
template <>
struct Describe<int> {
    static std::string name() { return "int"; }
};

template <>
struct Describe<bool> {
    static std::string name() { return "bool"; }
};

template <>
struct Describe<double> {
    static std::string name() { return "double"; }
};

template <>
struct Describe<std::string> {
    static std::string name() { return "string"; }
};

// Partial specialisations: a family of types each.
template <class T>
struct Describe<T*> {
    static std::string name() { return "pointer to " + Describe<T>::name(); }
};

template <class T>
struct Describe<const T> {
    static std::string name() { return "const " + Describe<T>::name(); }
};

template <class T>
struct Describe<std::vector<T>> {
    static std::string name() { return "vector of " + Describe<T>::name(); }
};

template <class K, class V>
struct Describe<std::map<K, V>> {
    static std::string name() {
        return "map from " + Describe<K>::name() + " to " + Describe<V>::name();
    }
};

template <class T>
std::string describe() {
    return Describe<T>::name();
}

}  // namespace dojo
