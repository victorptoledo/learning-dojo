import type { Post } from "./post.ts";

/** Home timelines with hybrid fan-out: push for normal authors, pull for celebrities. */
export class TimelineService {
  private readonly celebrityThreshold: number;
  private readonly inboxSize: number;
  private readonly now: () => number;
  private readonly followersOf = new Map<string, Set<string>>();
  private readonly followeesOf = new Map<string, Set<string>>();
  private readonly inboxes = new Map<string, Post[]>();
  private readonly pulled = new Map<string, Post[]>();
  private lastId = 0;
  private writes = 0;

  constructor(celebrityThreshold: number, inboxSize: number, now: () => number) {
    if (celebrityThreshold < 1 || inboxSize < 1) {
      throw new RangeError("threshold and inbox size must be at least 1");
    }
    this.celebrityThreshold = celebrityThreshold;
    this.inboxSize = inboxSize;
    this.now = now;
  }

  follow(follower: string, followee: string): void {
    if (follower === followee) {
      throw new RangeError("you cannot follow yourself");
    }
    getOrCreate(this.followersOf, followee, () => new Set<string>()).add(follower);
    getOrCreate(this.followeesOf, follower, () => new Set<string>()).add(followee);
  }

  unfollow(follower: string, followee: string): void {
    this.followersOf.get(followee)?.delete(follower);
    this.followeesOf.get(follower)?.delete(followee);
  }

  /** The current number of followers. */
  followers(user: string): number {
    return this.followersOf.get(user)?.size ?? 0;
  }

  /** Pushes to follower inboxes, or keeps the post for pulling when the author is a celebrity. */
  post(author: string): Post {
    const post: Post = { id: ++this.lastId, author, at: this.now() };
    if (this.followers(author) >= this.celebrityThreshold) {
      getOrCreate(this.pulled, author, () => []).push(post);
      return post;
    }
    for (const follower of this.followersOf.get(author) ?? []) {
      const inbox = getOrCreate(this.inboxes, follower, () => []);
      inbox.push(post);
      if (inbox.length > this.inboxSize) {
        inbox.shift();
      }
      this.writes++;
    }
    return post;
  }

  /** The newest posts of the accounts the user currently follows. */
  timeline(user: string, limit: number): Post[] {
    if (limit < 0) {
      throw new RangeError("limit cannot be negative");
    }
    const followees = this.followeesOf.get(user) ?? new Set<string>();
    const candidates = (this.inboxes.get(user) ?? []).filter((post) => followees.has(post.author));
    for (const followee of followees) {
      const posts = this.pulled.get(followee) ?? [];
      candidates.push(...posts.slice(Math.max(0, posts.length - limit)));
    }
    return candidates.sort((a, b) => b.at - a.at || b.id - a.id).slice(0, limit);
  }

  /** Inbox insertions done by fan-out so far. */
  inboxWrites(): number {
    return this.writes;
  }
}

function getOrCreate<V>(map: Map<string, V>, key: string, create: () => V): V {
  let value = map.get(key);
  if (value === undefined) {
    value = create();
    map.set(key, value);
  }
  return value;
}
