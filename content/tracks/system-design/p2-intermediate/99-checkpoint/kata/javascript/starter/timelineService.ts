import type { Post } from "./post.ts";

/** Home timelines with hybrid fan-out: push for normal authors, pull for celebrities. */
export class TimelineService {
  constructor(celebrityThreshold: number, inboxSize: number, now: () => number) {
    throw new Error("todo service");
  }

  follow(follower: string, followee: string): void {
    throw new Error("todo follow");
  }

  unfollow(follower: string, followee: string): void {
    throw new Error("todo unfollow");
  }

  /** The current number of followers. */
  followers(user: string): number {
    throw new Error("todo followers");
  }

  /** Pushes to follower inboxes, or keeps the post for pulling when the author is a celebrity. */
  post(author: string): Post {
    throw new Error("todo post");
  }

  /** The newest posts of the accounts the user currently follows. */
  timeline(user: string, limit: number): Post[] {
    throw new Error("todo timeline");
  }

  /** Inbox insertions done by fan-out so far. */
  inboxWrites(): number {
    throw new Error("todo inbox writes");
  }
}
