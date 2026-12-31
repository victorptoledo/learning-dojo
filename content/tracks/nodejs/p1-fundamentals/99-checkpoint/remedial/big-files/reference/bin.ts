// The entry point: node bin.ts <folder> [count]. You do not need to change it.
import { main } from "./big.ts";

process.exitCode = await main(process.argv.slice(2), {
  stdout: (line) => process.stdout.write(`${line}\n`),
  stderr: (line) => process.stderr.write(`${line}\n`),
});
