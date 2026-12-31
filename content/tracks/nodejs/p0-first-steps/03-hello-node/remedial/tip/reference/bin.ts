// The entry point: node bin.ts [--percent N] <amount>. You do not need to change it.
import { main } from "./tip.ts";

process.exitCode = main(process.argv.slice(2), {
  stdout: (line) => process.stdout.write(`${line}\n`),
  stderr: (line) => process.stderr.write(`${line}\n`),
});
