package bank_test

import (
	"errors"
	"go/ast"
	"io/fs"
	"path/filepath"
	"reflect"
	"strconv"
	"strings"
	"testing"

	"dojo/bank"
	"dojo/bank/adapters"
	"dojo/bank/domain"
	"dojo/bank/legacy"
)

type world struct {
	bank *adapters.InMemoryBank
	log  []domain.Transfer
}

func newWorld() *world { return &world{bank: adapters.NewInMemoryBank()} }

func (w *world) record() domain.TransferLog {
	return domain.LogFunc(func(t domain.Transfer) { w.log = append(w.log, t) })
}

func (w *world) service() *domain.TransferService {
	return domain.NewTransferService(w.bank, adapters.NewLegacyFxRates(legacy.FxFeed{}), w.bank, w.record())
}

func (w *world) open(t *testing.T, id, currency string, cents int64) {
	t.Helper()
	if err := w.bank.Open(domain.Account{ID: id, Currency: currency, BalanceCents: cents}); err != nil {
		t.Fatal(err)
	}
}

func (w *world) balance(id string) int64 {
	account, _ := w.bank.Find(id)
	return account.BalanceCents
}

func TestTransfersConvertWithTheRateOfTheFeed(t *testing.T) {
	w := newWorld()
	w.open(t, "eur", "EUR", 50_000)
	w.open(t, "usd", "USD", 0)
	transfer, err := w.service().Transfer("eur", "usd", 10_000)
	want := domain.Transfer{From: "eur", To: "usd", DebitedCents: 10_000, CreditedCents: 10_842, Rate: 1.0842}
	if err != nil || transfer != want {
		t.Fatalf("got %+v, %v", transfer, err)
	}
	if w.balance("eur") != 40_000 || w.balance("usd") != 10_842 || len(w.log) != 1 || w.log[0] != transfer {
		t.Errorf("balances %d and %d, log %v", w.balance("eur"), w.balance("usd"), w.log)
	}
}

func TestTheAntiCorruptionLayerInvertsOneWayPairsAndTranslatesErrors(t *testing.T) {
	rates := adapters.NewLegacyFxRates(legacy.FxFeed{})
	for _, tc := range []struct {
		from, to string
		want     float64
	}{{"GBP", "EUR", 1.165}, {"USD", "EUR", 0.922339}, {"EUR", "GBP", 0.858369}} {
		if got, err := rates.Rate(tc.from, tc.to); err != nil || got != tc.want {
			t.Errorf("Rate(%s, %s) = %v, %v; want %v", tc.from, tc.to, got, err, tc.want)
		}
	}
	if _, err := rates.Rate("EUR", "JPY"); !errors.Is(err, domain.ErrRateUnavailable) {
		t.Errorf("EUR to JPY gave %v", err)
	}
}

func TestTheInverseRateBringsTheMoneyBack(t *testing.T) {
	w := newWorld()
	w.open(t, "usd", "USD", 10_842)
	w.open(t, "eur", "EUR", 0)
	if _, err := w.service().Transfer("usd", "eur", 10_842); err != nil || w.balance("eur") != 10_000 {
		t.Errorf("got %d, %v", w.balance("eur"), err)
	}
}

func TestSameCurrencyTransfersNeverAskForARate(t *testing.T) {
	w := newWorld()
	w.open(t, "a", "EUR", 1_000)
	w.open(t, "b", "EUR", 0)
	noRates := domain.RatesFunc(func(from, to string) (float64, error) {
		t.Errorf("no rate needed for %s to %s", from, to)
		return 0, nil
	})
	if _, err := domain.NewTransferService(w.bank, noRates, w.bank, w.record()).Transfer("a", "b", 999); err != nil {
		t.Fatal(err)
	}
	if w.balance("a") != 1 || w.balance("b") != 999 {
		t.Errorf("balances %d and %d", w.balance("a"), w.balance("b"))
	}
}

func TestAFailedTransferLeavesEveryBalanceAlone(t *testing.T) {
	w := newWorld()
	w.open(t, "eur", "EUR", 1_000)
	w.open(t, "jpy", "JPY", 0)
	w.open(t, "eur2", "EUR", 0)
	s := w.service()
	for _, tc := range []struct {
		from, to string
		cents    int64
		want     error
	}{
		{"eur", "jpy", 100, domain.ErrRateUnavailable},
		{"eur", "eur2", 5_000, domain.ErrInsufficientFunds},
		{"eur", "ghost", 100, domain.ErrUnknownAccount},
		{"eur", "eur", 100, domain.ErrInvalidTransfer},
		{"eur", "jpy", 0, domain.ErrInvalidTransfer},
	} {
		if _, err := s.Transfer(tc.from, tc.to, tc.cents); !errors.Is(err, tc.want) {
			t.Errorf("Transfer(%s, %s, %d) = %v, want %v", tc.from, tc.to, tc.cents, err, tc.want)
		}
	}
	if _, err := s.Transfer("eur", "ghost", 100); err == nil || err.Error() != "unknown account: ghost" {
		t.Errorf("got %v, want unknown account: ghost", err)
	}
	if w.balance("eur") != 1_000 || w.balance("jpy") != 0 || w.balance("eur2") != 0 || len(w.log) != 0 {
		t.Errorf("a failure changed something: %d %d %d, log %v", w.balance("eur"), w.balance("jpy"), w.balance("eur2"), w.log)
	}
}

type failsOnSecondSave struct {
	bank  *adapters.InMemoryBank
	saves int
}

func (f *failsOnSecondSave) Find(id string) (domain.Account, bool) { return f.bank.Find(id) }

func (f *failsOnSecondSave) Save(account domain.Account) error {
	f.saves++
	if f.saves == 2 {
		return errors.New("disk full")
	}
	return f.bank.Save(account)
}

func TestTheUnitOfWorkRollsBackAHalfWrittenTransfer(t *testing.T) {
	w := newWorld()
	w.open(t, "a", "EUR", 1_000)
	w.open(t, "b", "EUR", 0)
	one := domain.RatesFunc(func(string, string) (float64, error) { return 1, nil })
	service := domain.NewTransferService(&failsOnSecondSave{bank: w.bank}, one, w.bank, w.record())
	if _, err := service.Transfer("a", "b", 400); err == nil || err.Error() != "disk full" {
		t.Errorf("got %v", err)
	}
	if w.balance("a") != 1_000 || w.balance("b") != 0 || len(w.log) != 0 {
		t.Errorf("the transaction must undo the first save: %d %d, log %v", w.balance("a"), w.balance("b"), w.log)
	}
}

func TestTheCompositionRootWiresTheRealAdapters(t *testing.T) {
	w := newWorld()
	w.open(t, "eur", "EUR", 100)
	w.open(t, "usd", "USD", 0)
	transfer, err := bank.TransferService(w.bank, legacy.FxFeed{}).Transfer("eur", "usd", 100)
	if err != nil || transfer.CreditedCents != 108 || w.balance("usd") != 108 {
		t.Errorf("got %+v, %v", transfer, err)
	}
}

func TestAccountsAreValues(t *testing.T) {
	account := domain.Account{ID: "x", Currency: "EUR", BalanceCents: 100}
	if withdrawn, err := account.Withdraw(60); err != nil || withdrawn != (domain.Account{ID: "x", Currency: "EUR", BalanceCents: 40}) {
		t.Errorf("got %+v, %v", withdrawn, err)
	}
	if account.BalanceCents != 100 {
		t.Errorf("Withdraw changed the original account")
	}
	if _, err := account.Withdraw(101); !errors.Is(err, domain.ErrInsufficientFunds) {
		t.Errorf("got %v", err)
	}
}

func TestStructureTheServiceDependsOnPortsOnly(t *testing.T) {
	ports := []reflect.Type{reflect.TypeFor[domain.Accounts](), reflect.TypeFor[domain.ExchangeRates](), reflect.TypeFor[domain.Transactions](), reflect.TypeFor[domain.TransferLog]()}
	for _, port := range ports {
		if port.Kind() != reflect.Interface {
			t.Errorf("%s must be an interface (a port)", port.Name())
		}
	}
	service := reflect.TypeFor[domain.TransferService]()
	if service.NumField() != 4 {
		t.Fatalf("TransferService should hold its four ports and nothing else; it has %d fields", service.NumField())
	}
	for i, port := range ports {
		if service.Field(i).Type != port {
			t.Errorf("field %d of TransferService should be a %s", i, port.Name())
		}
	}
	var memory any = adapters.NewInMemoryBank()
	_, isAccounts := memory.(domain.Accounts)
	_, isTransactions := memory.(domain.Transactions)
	var fx any = adapters.NewLegacyFxRates(legacy.FxFeed{})
	_, isRates := fx.(domain.ExchangeRates)
	if !isAccounts || !isTransactions || !isRates {
		t.Errorf("InMemoryBank must implement Accounts and Transactions, LegacyFxRates ExchangeRates")
	}
}

// goFiles lists the non-test Go files under dir.
func goFiles(dir string) []string {
	var files []string
	_ = filepath.WalkDir(dir, func(path string, entry fs.DirEntry, err error) error {
		if err == nil && !entry.IsDir() && strings.HasSuffix(path, ".go") && !strings.HasSuffix(path, "_test.go") {
			files = append(files, filepath.ToSlash(path))
		}
		return nil
	})
	return files
}

func TestStructureTheDomainKnowsNoAdapterAndNoLegacyCode(t *testing.T) {
	domainFiles := goFiles("domain")
	if len(domainFiles) < 3 {
		t.Fatalf("expected the model, the ports and the service in domain/")
	}
	for _, file := range domainFiles {
		tree := source(t, file)
		for _, spec := range tree.Imports {
			path, _ := strconv.Unquote(spec.Path.Value)
			if path == "dojo/bank" || strings.HasPrefix(path, "dojo/bank/adapters") || strings.HasPrefix(path, "dojo/bank/legacy") || path == "os" {
				t.Errorf("%s must not import %s", file, path)
			}
		}
		for _, call := range calls(tree) {
			if strings.HasPrefix(call, "fmt.Print") {
				t.Errorf("%s must not print: that is an adapter's job", file)
			}
		}
	}
	for _, file := range goFiles(".") {
		if strings.HasPrefix(file, "adapters/") || strings.HasPrefix(file, "legacy/") || file == "app.go" {
			continue
		}
		mentions := count(source(t, file), func(n ast.Node) bool {
			sel, ok := n.(*ast.SelectorExpr)
			return ok && sel.Sel.Name == "FxFeed"
		})
		if mentions > 0 {
			t.Errorf("%s: only the adapters and app.go may know the feed", file)
		}
	}
}
