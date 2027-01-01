/** A post: ids grow with every post, `at` (milliseconds) comes from the service's clock. */
export interface Post {
  readonly id: number;
  readonly author: string;
  readonly at: number;
}
