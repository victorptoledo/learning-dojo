package jwt_test

import (
	"testing"
	"time"

	"dojo/jwt"
)

func TestVerifiesItsOwnTokens(t *testing.T) {
	service := jwt.NewService([]byte("a-secret-of-thirty-two-bytes-or-more"), time.Now)
	token, err := service.Issue("ada", []string{"USER"}, 5*time.Minute)
	if err != nil {
		t.Fatal(err)
	}
	claims, err := service.Verify(token)
	if err != nil || claims.Subject != "ada" {
		t.Errorf("Verify() = %v, %v, want the claims of ada", claims, err)
	}
}
