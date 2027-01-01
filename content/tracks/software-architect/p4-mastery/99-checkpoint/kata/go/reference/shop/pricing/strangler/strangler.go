// Package strangler moves the shop from the legacy pricing to the modern one, a category at a time.
package strangler

import (
	"cmp"
	"fmt"
	"slices"
	"strconv"

	"dojo/shop/pricing"
)

type Mode string

const (
	Legacy Mode = "legacy"
	Shadow Mode = "shadow"
	Modern Mode = "modern"
)

const cleanComparisonsBeforeCutover = 3

// Mismatch is a shadow run where the modern price differed: Modern is the price or "error: ...".
type Mismatch struct {
	Request     pricing.Request
	LegacyCents int64
	Modern      string
}

type shadowRun struct {
	compared int
	dirty    bool
}

// Pricing routes each category to the legacy pricing, to a shadow run of both, or to the modern
// one. A category cuts over only after a clean shadow run.
type Pricing struct {
	legacy, modern pricing.Pricer
	modes          map[pricing.Category]Mode
	runs           map[pricing.Category]*shadowRun
	mismatches     []Mismatch
}

func New(legacy, modern pricing.Pricer) *Pricing {
	return &Pricing{
		legacy: legacy, modern: modern, modes: map[pricing.Category]Mode{}, runs: map[pricing.Category]*shadowRun{},
	}
}

func (p *Pricing) Mode(category pricing.Category) Mode {
	return cmp.Or(p.modes[category], Legacy)
}

// Mismatches returns a copy of the log, oldest first.
func (p *Pricing) Mismatches() []Mismatch {
	return slices.Clone(p.mismatches)
}

func (p *Pricing) Route(category pricing.Category, mode Mode) error {
	if mode == Modern && !p.readyToCutOver(category) {
		return fmt.Errorf("%s needs a clean shadow run first", category)
	}
	if mode == Shadow && p.Mode(category) != Shadow {
		p.runs[category] = &shadowRun{}
	}
	p.modes[category] = mode
	return nil
}

func (p *Pricing) PriceCents(request pricing.Request) (int64, error) {
	switch p.Mode(request.Category) {
	case Shadow:
		return p.shadow(request)
	case Modern:
		return p.modern.PriceCents(request)
	default:
		return p.legacy.PriceCents(request)
	}
}

func (p *Pricing) shadow(request pricing.Request) (int64, error) {
	expected, err := p.legacy.PriceCents(request)
	if err != nil {
		return 0, err
	}
	run := p.runs[request.Category]
	run.compared++
	if actual := p.modernResult(request); actual != strconv.FormatInt(expected, 10) {
		run.dirty = true
		p.mismatches = append(p.mismatches, Mismatch{Request: request, LegacyCents: expected, Modern: actual})
	}
	return expected, nil
}

// modernResult is the modern answer as text: a modern failure must never fail the customer.
func (p *Pricing) modernResult(request pricing.Request) string {
	cents, err := p.modern.PriceCents(request)
	if err != nil {
		return "error: " + err.Error()
	}
	return strconv.FormatInt(cents, 10)
}

func (p *Pricing) readyToCutOver(category pricing.Category) bool {
	if p.Mode(category) != Shadow {
		return false
	}
	run := p.runs[category]
	return !run.dirty && run.compared >= cleanComparisonsBeforeCutover
}
