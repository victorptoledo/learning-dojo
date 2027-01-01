package mvvm

import (
	"errors"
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
	// TODO: recompute EmailError, PasswordError and CanSubmit when an input changes
	return form
}

// Submit creates the account, and says whether it did.
func (f *SignUpViewModel) Submit() (bool, error) {
	panic("todo create the account")
}
