#include "logconv.hpp"

namespace dojo {

std::expected<Record, ParseError> parse_line(std::string_view line) {
    (void)line;
    return std::unexpected(ParseError{1, ParseErrorKind::BadTime});  // TODO
}

}  // namespace dojo
