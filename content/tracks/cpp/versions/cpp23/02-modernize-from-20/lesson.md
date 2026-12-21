# Modernize C++20 Code

A reporting module was written for C++20 and now builds as C++23. It is correct, but it works
around what C++23 has built in: index loops instead of `views::enumerate`, `zip` and `chunk`,
`push_back` instead of `ranges::to`, `find` instead of `contains`, and
`std::fputs(std::format(...))` instead of `std::println`. Rewrite them without changing what the
code does. Press **Enter** to create the kata folder and open it.
