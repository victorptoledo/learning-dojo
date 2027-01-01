package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dojo.mvvm.AccountService;
import dojo.mvvm.AccountTakenException;
import dojo.mvvm.Observable;
import dojo.mvvm.SignUpViewModel;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class MvvmGradingTest {
    @Test
    void an_observable_emits_now_then_only_on_change_until_unsubscribed() {
        Observable<String> name = new Observable<>("a");
        List<String> seen = new ArrayList<>();
        Runnable stop = name.subscribe(seen::add);
        name.set("b");
        name.set("b");
        name.set(null);
        name.set(null);
        stop.run();
        name.set("c");
        assertEquals(java.util.Arrays.asList("a", "b", null), seen);
        assertEquals("c", name.get());
    }

    @Test
    void a_listener_may_unsubscribe_while_being_notified() {
        Observable<Integer> n = new Observable<>(0);
        List<Integer> seen = new ArrayList<>();
        Runnable[] stop = new Runnable[1];
        stop[0] = n.subscribe(v -> {
            seen.add(v);
            if (v == 1) {
                stop[0].run();
            }
        });
        List<Integer> other = new ArrayList<>();
        n.subscribe(other::add);
        n.set(1);
        n.set(2);
        assertEquals(List.of(0, 1), seen);
        assertEquals(List.of(0, 1, 2), other);
    }

    final List<String> created = new ArrayList<>();
    final AccountService service = (email, password) -> created.add(email + "/" + password);

    @Test
    void errors_appear_only_for_invalid_non_empty_input() {
        SignUpViewModel vm = new SignUpViewModel(service);
        assertNull(vm.emailError().get());
        for (String bad : List.of("ana", "ana@", "@x.com", "ana@x", "a@b@c.com", "ana@x.", "a na@x.com")) {
            vm.email().set(bad);
            assertEquals("Enter a valid email", vm.emailError().get(), bad);
        }
        vm.email().set("ana@example.com");
        assertNull(vm.emailError().get());
        vm.email().set("");
        assertNull(vm.emailError().get());
        vm.password().set("short");
        assertEquals("At least 8 characters", vm.passwordError().get());
        vm.password().set("long enough");
        assertNull(vm.passwordError().get());
    }

    @Test
    void can_submit_follows_the_inputs_and_a_bound_view_sees_every_change() {
        SignUpViewModel vm = new SignUpViewModel(service);
        List<Boolean> button = new ArrayList<>();
        vm.canSubmit().subscribe(button::add);
        vm.email().set("ana@example.com");
        vm.password().set("secret-pass");
        vm.password().set("secret-pass2");
        vm.email().set("nope");
        assertEquals(List.of(false, true, false), button);
        assertFalse(vm.submit());
        assertTrue(created.isEmpty());
    }

    @Test
    void submit_disables_the_button_while_working_and_reports_success() {
        List<Boolean> duringCall = new ArrayList<>();
        SignUpViewModel[] holder = new SignUpViewModel[1];
        SignUpViewModel vm = new SignUpViewModel((email, password) -> {
            duringCall.add(holder[0].canSubmit().get());
            created.add(email + "/" + password);
        });
        holder[0] = vm;
        List<String> statuses = new ArrayList<>();
        vm.status().subscribe(statuses::add);
        vm.email().set("  ana@example.com ");
        vm.password().set("secret-pass");
        assertTrue(vm.submit());
        assertEquals(List.of(false), duringCall);
        assertEquals(List.of("ana@example.com/secret-pass"), created);
        assertEquals(List.of("", "Creating account...", "Account created"), statuses);
        assertEquals("", vm.password().get());
        assertFalse(vm.canSubmit().get());
    }

    @Test
    void a_taken_email_is_reported_and_the_form_can_be_submitted_again() {
        SignUpViewModel vm = new SignUpViewModel((email, password) -> {
            throw new AccountTakenException(email);
        });
        vm.email().set("ana@example.com");
        vm.password().set("secret-pass");
        assertFalse(vm.submit());
        assertEquals("Email already registered", vm.status().get());
        assertEquals("secret-pass", vm.password().get());
        assertTrue(vm.canSubmit().get());
    }
}
