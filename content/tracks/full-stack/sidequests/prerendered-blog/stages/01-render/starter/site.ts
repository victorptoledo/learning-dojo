// A pre-rendered blog: HTML rendering, a static build, incremental regeneration and the server.
// The README of each stage lists the rules.

export interface Post {
  slug: string;
  title: string;
  date: string;
  body: string;
  tags: string[];
}

export function escapeHtml(text: string): string {
  throw new Error(`todo: escape ${text.length} characters`);
}

export function embedJson(value: unknown): string {
  throw new Error(`todo: embed ${typeof value}`);
}

export function validatePost(post: Post): void {
  throw new Error(`todo: validate ${post.slug}`);
}

export function renderPost(post: Post): string {
  throw new Error(`todo: render ${post.slug}`);
}

export function renderIndex(posts: Post[]): string {
  throw new Error(`todo: render ${posts.length} posts`);
}
