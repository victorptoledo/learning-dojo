package sheet

// Style is intrinsic, immutable state shared by every cell that looks the same (Flyweight).
type Style struct {
	bold  bool
	color string
}

// Bold reports whether the text is bold.
func (s *Style) Bold() bool { return s.bold }

// Color is the text colour.
func (s *Style) Color() string { return s.color }

// styles is the flyweight factory: one *Style per distinct look.
type styles struct {
	pool  map[Style]*Style
	plain *Style
}

func newStyles() *styles {
	f := &styles{pool: map[Style]*Style{}}
	f.plain = f.of(false, "black")
	return f
}

func (f *styles) of(bold bool, color string) *Style {
	key := Style{bold: bold, color: color}
	if shared, ok := f.pool[key]; ok {
		return shared
	}
	shared := &key
	f.pool[key] = shared
	return shared
}
