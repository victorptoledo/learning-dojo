package dojo_test

import (
	"errors"
	"fmt"
	"slices"
	"testing"

	"dojo/mvvm"
)

func record[T comparable](observable *mvvm.Observable[T]) (seen *[]T, stop func()) {
	seen = new([]T)
	return seen, observable.Subscribe(func(value T) { *seen = append(*seen, value) })
}

func TestAnObservableEmitsNowThenOnlyOnChangeUntilUnsubscribed(t *testing.T) {
	name := mvvm.NewObservable("a")
	seen, stop := record(name)
	for _, value := range []string{"b", "b", "", ""} {
		name.Set(value)
	}
	stop()
	name.Set("c")
	if want := []string{"a", "b", ""}; !slices.Equal(*seen, want) || name.Get() != "c" {
		t.Errorf("seen %q and now %q, want %q and \"c\"", *seen, name.Get(), want)
	}
}

func TestAListenerMayUnsubscribeWhileBeingNotified(t *testing.T) {
	number := mvvm.NewObservable(0)
	var seen []int
	var stop func()
	stop = number.Subscribe(func(value int) {
		seen = append(seen, value)
		if value == 1 {
			stop()
		}
	})
	other, _ := record(number)
	number.Set(1)
	number.Set(2)
	if !slices.Equal(seen, []int{0, 1}) || !slices.Equal(*other, []int{0, 1, 2}) {
		t.Errorf("seen %v and %v, want [0 1] and [0 1 2]", seen, *other)
	}
}

type fakeAccounts struct {
	created  []string
	onCreate func() error
}

func (f *fakeAccounts) Create(email, password string) error {
	f.created = append(f.created, email+"/"+password)
	if f.onCreate == nil {
		return nil
	}
	return f.onCreate()
}

func TestErrorsAppearOnlyForInvalidNonEmptyInput(t *testing.T) {
	form := mvvm.NewSignUpViewModel(&fakeAccounts{})
	const invalid = "Enter a valid email"
	for _, c := range []struct{ email, want string }{
		{"", ""}, {"ana", invalid}, {"ana@", invalid}, {"@x.com", invalid}, {"ana@x", invalid}, {"a@b@c.com", invalid},
		{"ana@x.", invalid}, {"a na@x.com", invalid}, {"ana@.com", invalid}, {"ana@example.com", ""}, {"x", invalid}, {"", ""},
	} {
		if form.Email.Set(c.email); form.EmailError.Get() != c.want {
			t.Errorf("EmailError for %q = %q, want %q", c.email, form.EmailError.Get(), c.want)
		}
	}
	for _, c := range []struct{ password, want string }{{"short", "At least 8 characters"}, {"long enough", ""}, {"", ""}} {
		if form.Password.Set(c.password); form.PasswordError.Get() != c.want {
			t.Errorf("PasswordError for %q = %q, want %q", c.password, form.PasswordError.Get(), c.want)
		}
	}
}

func TestCanSubmitFollowsTheInputsAndABoundViewSeesEveryChange(t *testing.T) {
	accounts := &fakeAccounts{}
	form := mvvm.NewSignUpViewModel(accounts)
	button, _ := record(form.CanSubmit)
	form.Email.Set("ana@example.com")
	form.Password.Set("secret-pass")
	form.Password.Set("secret-pass2")
	form.Email.Set("nope")
	if want := []bool{false, true, false}; !slices.Equal(*button, want) {
		t.Errorf("the button saw %v, want %v", *button, want)
	}
	if done, err := form.Submit(); done || err != nil || len(accounts.created) != 0 {
		t.Errorf("Submit() = %v, %v and created %v; want nothing", done, err, accounts.created)
	}
}

func TestSubmitDisablesTheButtonWhileWorkingAndReportsSuccess(t *testing.T) {
	accounts := &fakeAccounts{}
	form := mvvm.NewSignUpViewModel(accounts)
	accounts.onCreate = func() error {
		if form.CanSubmit.Get() {
			t.Error("CanSubmit should be false while the account is being created")
		}
		return nil
	}
	statuses, _ := record(form.Status)
	form.Email.Set("  ana@example.com ")
	form.Password.Set("secret-pass")
	if done, err := form.Submit(); !done || err != nil {
		t.Errorf("Submit() = %v, %v; want true", done, err)
	}
	if want := []string{"ana@example.com/secret-pass"}; !slices.Equal(accounts.created, want) {
		t.Errorf("created %v, want %v", accounts.created, want)
	}
	if want := []string{"", "Creating account...", "Account created"}; !slices.Equal(*statuses, want) {
		t.Errorf("statuses %q, want %q", *statuses, want)
	}
	if form.Password.Get() != "" || form.CanSubmit.Get() {
		t.Error("after a success the password should be cleared and the button disabled")
	}
}

func TestAFailedSubmitKeepsTheInputsAndCanBeRepeated(t *testing.T) {
	offline := errors.New("offline")
	for _, c := range []struct {
		failure, want error
		status        string
	}{{fmt.Errorf("ana: %w", mvvm.ErrAccountTaken), nil, "Email already registered"}, {offline, offline, ""}} {
		form := mvvm.NewSignUpViewModel(&fakeAccounts{onCreate: func() error { return c.failure }})
		form.Email.Set("ana@example.com")
		form.Password.Set("secret-pass")
		if done, err := form.Submit(); done || !errors.Is(err, c.want) {
			t.Errorf("Submit() = %v, %v; want false, %v", done, err, c.want)
		}
		if form.Status.Get() != c.status || form.Password.Get() != "secret-pass" || !form.CanSubmit.Get() {
			t.Errorf("after %v: status %q, password %q, can submit %v", c.failure, form.Status.Get(), form.Password.Get(), form.CanSubmit.Get())
		}
	}
}
