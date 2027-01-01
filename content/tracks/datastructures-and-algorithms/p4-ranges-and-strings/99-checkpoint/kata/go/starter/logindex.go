package logindex

// Index is an editable log that answers range questions about the patterns it watches.
type Index struct{}

// New returns an empty log that watches no pattern.
func New() *Index {
	panic("todo new")
}

// Watch starts counting a pattern, in the lines already there too.
func (x *Index) Watch(pattern string) error {
	panic("todo watch")
}

// Append adds a line at the end and returns its number, counting from 0.
func (x *Index) Append(line string) (int, error) {
	panic("todo append")
}

// Replace replaces the text of a line.
func (x *Index) Replace(number int, line string) error {
	panic("todo replace")
}

// Len is the number of lines.
func (x *Index) Len() int {
	panic("todo len")
}

// Line is the text of a line.
func (x *Index) Line(number int) (string, error) {
	panic("todo line")
}

// Count is the number of occurrences of a watched pattern in the lines [from, to).
func (x *Index) Count(pattern string, from, to int) (int, error) {
	panic("todo count")
}

// FirstLineWith is the first line at or after from that contains the pattern, or -1.
func (x *Index) FirstLineWith(pattern string, from int) (int, error) {
	panic("todo first line with")
}

// BusiestLine is the line of [from, to) with the most occurrences, the first one on ties.
func (x *Index) BusiestLine(pattern string, from, to int) (int, error) {
	panic("todo busiest line")
}
