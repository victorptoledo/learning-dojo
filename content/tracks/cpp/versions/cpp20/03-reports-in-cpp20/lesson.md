# Reports in C++20

A reporting tool still builds with `-std=c++20`, because one of the compilers it supports has no
C++23 library yet. Write its five helpers the C++20 way: index loops where C++23 has
`views::enumerate`, `views::zip` and `views::chunk`, `std::format` where it has `std::print`,
and `find` where it has `contains`. The kata is pinned to C++20, so the C++23 names do not
compile. Press **Enter** to create the kata folder and open it.
