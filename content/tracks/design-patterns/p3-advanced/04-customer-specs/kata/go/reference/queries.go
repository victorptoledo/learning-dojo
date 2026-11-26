package customers

import "strings"

// SqlWhere is a WHERE clause with ? placeholders and the values that go in them, in order.
type SqlWhere struct {
	Clause string
	Params []any
}

// Where is the SQL interpreter of a spec: values always travel as parameters.
func Where(spec CustomerSpec) SqlWhere {
	var params []any
	clause := render(spec, &params)
	return SqlWhere{Clause: clause, Params: params}
}

func render(spec CustomerSpec, params *[]any) string {
	switch s := spec.(type) {
	case IsActive:
		return "active = TRUE"
	case InCountry:
		*params = append(*params, s.Country)
		return "country = ?"
	case MinOrders:
		*params = append(*params, s.Count)
		return "orders >= ?"
	case And:
		return "(" + render(s.Left, params) + " AND " + render(s.Right, params) + ")"
	case Or:
		return "(" + render(s.Left, params) + " OR " + render(s.Right, params) + ")"
	case Not:
		return "NOT " + wrap(render(s.Spec, params))
	}
	panic("CustomerSpec has exactly six kinds")
}

func wrap(clause string) string {
	if strings.HasPrefix(clause, "(") {
		return clause
	}
	return "(" + clause + ")"
}
