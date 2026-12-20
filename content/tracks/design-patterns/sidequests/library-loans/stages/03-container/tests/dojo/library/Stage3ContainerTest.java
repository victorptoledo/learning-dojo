package dojo.library;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotSame;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.library.Container.Scope;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import org.junit.jupiter.api.Test;

class Stage3ContainerTest {

    record Settings(int maxLoans) {}

    record LoanRules(Settings settings, Clock clock) {}

    record Desk(LoanRules rules, Database db) {}

    record Chicken(Egg egg) {}

    record Egg(Chicken chicken) {}

    private final Container c = new Container();

    private void wire() {
        c.register(Settings.class, x -> new Settings(3), Scope.SINGLETON);
        c.register(Clock.class, x -> Clock.fixed(Instant.parse("2026-03-10T09:00:00Z"), ZoneOffset.UTC), Scope.SINGLETON);
        c.register(Database.class, x -> new Database(), Scope.SINGLETON);
        c.register(LoanRules.class, x -> new LoanRules(x.get(Settings.class), x.get(Clock.class)), Scope.TRANSIENT);
        c.register(Desk.class, x -> new Desk(x.get(LoanRules.class), x.get(Database.class)), Scope.TRANSIENT);
    }

    @Test
    void dependenciesAreBuiltThroughTheContainer() {
        wire();
        Desk desk = c.get(Desk.class);
        assertEquals(3, desk.rules().settings().maxLoans());
        assertEquals(Instant.parse("2026-03-10T09:00:00Z"), desk.rules().clock().instant());
    }

    @Test
    void singletonsAreSharedAndTransientsAreNot() {
        wire();
        Desk one = c.get(Desk.class);
        Desk two = c.get(Desk.class);
        assertNotSame(one, two);
        assertNotSame(one.rules(), two.rules());
        assertSame(one.db(), two.db());
        assertSame(one.rules().settings(), two.rules().settings());
        assertEquals(2 + 2 + 3, c.created);
    }

    @Test
    void singletonsAreCreatedOnlyWhenFirstNeeded() {
        wire();
        c.get(Settings.class);
        assertEquals(1, c.created);
    }

    @Test
    void aMissingRegistrationSaysWhoNeededIt() {
        c.register(Settings.class, x -> new Settings(3), Scope.SINGLETON);
        c.register(LoanRules.class, x -> new LoanRules(x.get(Settings.class), x.get(Clock.class)), Scope.TRANSIENT);
        c.register(Desk.class, x -> new Desk(x.get(LoanRules.class), x.get(Database.class)), Scope.TRANSIENT);
        IllegalStateException e = assertThrows(IllegalStateException.class, () -> c.get(Desk.class));
        assertEquals("no registration for Clock (needed by Desk -> LoanRules)", e.getMessage());
        assertEquals("no registration for Clock", assertThrows(IllegalStateException.class, () -> c.get(Clock.class)).getMessage());
    }

    @Test
    void cyclesAreReportedWithTheirPath() {
        c.register(Chicken.class, x -> new Chicken(x.get(Egg.class)), Scope.SINGLETON);
        c.register(Egg.class, x -> new Egg(x.get(Chicken.class)), Scope.SINGLETON);
        IllegalStateException e = assertThrows(IllegalStateException.class, () -> c.get(Chicken.class));
        assertEquals("cycle: Chicken -> Egg -> Chicken", e.getMessage());
        assertEquals("cycle: Egg -> Chicken -> Egg", assertThrows(IllegalStateException.class, () -> c.get(Egg.class)).getMessage());
    }

    @Test
    void aTypeIsRegisteredOnce() {
        c.register(Settings.class, x -> new Settings(3), Scope.SINGLETON);
        assertThrows(IllegalStateException.class, () -> c.register(Settings.class, x -> new Settings(4), Scope.SINGLETON));
    }
}
