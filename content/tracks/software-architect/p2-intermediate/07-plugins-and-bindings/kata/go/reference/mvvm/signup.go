package mvvm

import (
	"errors"
	"regexp"
	"strings"
	"unicode/utf8"
)

// ErrAccountTaken says that the email already has an account.
var ErrAccountTaken = errors.New("email already registered")

// AccountService is the model side: it creates accounts.
type AccountService interface {
	// Create returns ErrAccountTaken when the email is in use.
	Create(email, password string) error
}

// SignUpViewModel is the view model of a sign-up form: no UI types, only observables and commands.
type SignUpViewModel struct {
	Email, Password           *Observable[string]
	EmailError, PasswordError *Observable[string]
	CanSubmit                 *Observable[bool]
	Status                    *Observable[string]

	accounts AccountService
	busy     bool
}

func NewSignUpViewModel(accounts AccountService) *SignUpViewModel {
	form := &SignUpViewModel{
		Email:         NewObservable(""),
		Password:      NewObservable(""),
		EmailError:    NewObservable(""),
		PasswordError: NewObservable(""),
		CanSubmit:     NewObservable(false),
		Status:        NewObservable(""),
		accounts:      accounts,
	}
	form.Email.Subscribe(func(string) { form.update() })
	form.Password.Subscribe(func(string) { form.update() })
	return form
}

// Submit creates the account, and says whether it did.
func (f *SignUpViewModel) Submit() (bool, error) {
	if !f.CanSubmit.Get() {
		return false, nil
	}
	f.busy = true
	f.update()
	defer func() {
		f.busy = false
		f.update()
	}()
	f.Status.Set("Creating account...")
	err := f.accounts.Create(strings.TrimSpace(f.Email.Get()), f.Password.Get())
	switch {
	case errors.Is(err, ErrAccountTaken):
		f.Status.Set("Email already registered")
		return false, nil
	case err != nil:
		f.Status.Set("")
		return false, err
	}
	f.Status.Set("Account created")
	f.Password.Set("")
	return true, nil
}

var validEmail = regexp.MustCompile(`^[^\s@]+@[^\s@]+\.[^\s@]+$`)

func (f *SignUpViewModel) update() {
	email, password := strings.TrimSpace(f.Email.Get()), f.Password.Get()
	valid, longEnough := validEmail.MatchString(email), utf8.RuneCountInString(password) >= 8
	emailError, passwordError := "", ""
	if email != "" && !valid {
		emailError = "Enter a valid email"
	}
	if password != "" && !longEnough {
		passwordError = "At least 8 characters"
	}
	f.EmailError.Set(emailError)
	f.PasswordError.Set(passwordError)
	f.CanSubmit.Set(valid && longEnough && !f.busy)
}
