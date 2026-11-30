package dojo.apilint;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class Stage3CommandTest {

    @TempDir
    Path dir;

    record Result(int code, List<String> out, String err) {
    }

    private Path write(String name, String... lines) throws IOException {
        Path file = dir.resolve(name);
        Files.writeString(file, String.join("\n", lines) + "\n", StandardCharsets.UTF_8);
        return file;
    }

    private Result run(String... args) {
        var out = new ByteArrayOutputStream();
        var err = new ByteArrayOutputStream();
        int code = LintCommand.run(args, new PrintStream(out, true, StandardCharsets.UTF_8),
                new PrintStream(err, true, StandardCharsets.UTF_8));
        return new Result(code, out.toString(StandardCharsets.UTF_8).lines().toList(), err.toString(StandardCharsets.UTF_8));
    }

    @Test
    void everyRuleHasADefaultSeverity() {
        assertEquals(16, LintCommand.RULES.size());
        assertEquals("error", LintCommand.RULES.get("no-verbs"));
        assertEquals("error", LintCommand.RULES.get("problem-details"));
        assertEquals("warning", LintCommand.RULES.get("kebab-case"));
        assertEquals("warning", LintCommand.RULES.get("pagination"));
    }

    @Test
    void aCleanFileExits0() throws IOException {
        Path file = write("api.routes", "GET /products 200 400 problem paged");
        Result result = run("lint", file.toString());
        assertEquals(0, result.code(), result.err());
        assertEquals(List.of("0 errors, 0 warnings"), result.out());
    }

    @Test
    void findingsPrintWithFileLineAndSeverity() throws IOException {
        Path file = write("api.routes", "GET /products 200", "POST /getProducts 201");
        Result result = run("lint", file.toString());
        assertEquals(1, result.code());
        assertEquals(List.of(
                file + ":1: warning: pagination: a GET on a collection must be paged: add the paged flag",
                file + ":2: warning: kebab-case: segment 'getProducts' is not kebab-case",
                file + ":2: error: no-verbs: segment 'getProducts' is a verb: name the resource, let the method be the verb",
                "1 errors, 2 warnings"), result.out());
    }

    @Test
    void warningsAloneExit0UnlessStrict() throws IOException {
        Path file = write("api.routes", "GET /orders 200");
        assertEquals(0, run("lint", file.toString()).code());
        assertEquals(1, run("lint", file.toString(), "--strict").code());
    }

    @Test
    void theConfigNextToTheFileChangesSeverities() throws IOException {
        Path file = write("api.routes", "GET /orders 200", "POST /getOrders 200");
        write(".apilint", "# our rules", "off pagination", "warning no-verbs", "error kebab-case", "");
        Result result = run("lint", file.toString());
        assertEquals(1, result.code());
        assertEquals(List.of(
                file + ":2: error: kebab-case: segment 'getOrders' is not kebab-case",
                file + ":2: warning: no-verbs: segment 'getOrders' is a verb: name the resource, let the method be the verb",
                file + ":2: error: post-create: POST to a collection should answer 201 Created",
                "2 errors, 1 warnings"), result.out());
    }

    @Test
    void aConfigWithAnUnknownRuleIsExit2() throws IOException {
        Path file = write("api.routes", "GET /orders 200 paged");
        write(".apilint", "off pagination", "off no-nouns");
        Result result = run("lint", file.toString());
        assertEquals(2, result.code());
        assertTrue(result.err().contains(".apilint line 2: unknown rule 'no-nouns'"), result.err());
    }

    @Test
    void aMalformedConfigLineIsExit2() throws IOException {
        Path file = write("api.routes", "GET /orders 200 paged");
        write(".apilint", "disable pagination");
        Result result = run("lint", file.toString());
        assertEquals(2, result.code());
        assertTrue(result.err().contains(".apilint line 1"), result.err());
    }

    @Test
    void usageAndMissingFilesAreExit2() {
        assertEquals(2, run().code());
        assertEquals(2, run("lint").code());
        assertEquals(2, run("check", "x").code());
        assertEquals(2, run("lint", dir.resolve("none.routes").toString()).code());
        assertEquals(2, run("lint", "a", "--loud").code());
    }
}
