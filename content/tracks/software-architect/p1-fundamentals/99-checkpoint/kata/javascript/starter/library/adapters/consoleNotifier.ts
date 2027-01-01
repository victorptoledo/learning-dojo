/** Messages to members, on the console. */
export const consoleNotifier = {
  send(memberId: string, message: string): void {
    console.log(`to ${memberId}: ${message}`);
  },
};
