import { readJson, Router, type Reply } from "./http.ts";
import { BadRequest, isStatus, parseNewIssue, parsePatch, parseProject, type Issue } from "./issues.ts";
import { toProblem } from "./problems.ts";
import type { Tracker } from "./tracker.ts";

/** The HTTP side of the issue tracker. */
export function createApi(tracker: Tracker): Router {
  return new Router()
    .onError(toProblem)
    .on("POST", "/projects", (request) => ({
      status: 201,
      body: tracker.createProject(parseProject(readJson(request))),
    }))
    .on("POST", "/projects/:key/issues", (request) => {
      const { key } = request.params;
      const issue = tracker.createIssue(key, parseNewIssue(readJson(request)));
      return withETag(issue, 201, { Location: `/projects/${key}/issues/${issue.number}` });
    })
    .on("GET", "/projects/:key/issues", ({ params, url }) => {
      const status = url.searchParams.get("status");
      if (status !== null && !isStatus(status)) throw new BadRequest(`unknown status ${status}`);
      const page = Number(url.searchParams.get("page") ?? 0);
      const size = Number(url.searchParams.get("size") ?? 20);
      if (!Number.isInteger(page) || page < 0) throw new BadRequest("page must be 0 or more");
      if (!Number.isInteger(size) || size < 1 || size > 50) throw new BadRequest("size must be 1 to 50");
      const assignee = url.searchParams.get("assignee");
      return { status: 200, body: tracker.search(params.key, { status, assignee, page, size }) };
    })
    .on("GET", "/projects/:key/issues/:number", ({ params }) =>
      withETag(tracker.get(params.key, Number(params.number))),
    )
    .on("PATCH", "/projects/:key/issues/:number", (request) => {
      const { key, number } = request.params;
      const patch = parsePatch(readJson(request));
      return withETag(tracker.patch(key, Number(number), versionIn(request.headers["if-match"]), patch));
    });
}

function withETag(issue: Issue, status = 200, headers = {}): Reply {
  return { status, headers: { ...headers, ETag: `"${issue.version}"` }, body: issue };
}

/** `"3"` is 3, and a text that is not a number is a version that never matches. */
function versionIn(ifMatch: string | undefined): number | undefined {
  if (ifMatch === undefined) return undefined;
  return /^"\d+"$/.test(ifMatch) ? Number(ifMatch.slice(1, -1)) : -1;
}
