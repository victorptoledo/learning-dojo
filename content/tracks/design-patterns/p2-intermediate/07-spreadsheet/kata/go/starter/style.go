package sheet

// Style is how a cell looks. todo: share one *Style per distinct look (see README.md).
type Style struct {
	bold  bool
	color string
}

// Bold reports whether the text is bold.
func (s *Style) Bold() bool { return s.bold }

// Color is the text colour.
func (s *Style) Color() string { return s.color }
