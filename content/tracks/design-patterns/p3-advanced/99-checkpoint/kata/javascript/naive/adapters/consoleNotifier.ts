// Mail, for now, is a line on the console.
import type { Student } from "../domain/model.ts";
import type { Notifier } from "../domain/ports.ts";

export class ConsoleNotifier implements Notifier {
  send(student: Student, message: string): void {
    console.log(`MAIL ${student.name}: ${message}`);
  }
}
