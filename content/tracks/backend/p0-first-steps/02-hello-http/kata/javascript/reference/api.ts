import { parseUpdate, type Article, type ArticleStore } from "./articles.ts";
import { HttpError, readJson, Router, type Reply } from "./http.ts";

const etagOf = ({ version }: Article) => `"v${version}"`;

/** GET and PUT /articles/{id}, with the HTTP rules of the README. */
export function createApi(store: ArticleStore): Router {
  const find = (id: string): Article => {
    const article = store.find(Number(id));
    if (!article) throw new HttpError(404, `no article ${id}`);
    return article;
  };
  return new Router()
    .on("GET", "/articles/:id", ({ params, headers }): Reply => {
      const article = find(params.id);
      const ETag = etagOf(article);
      if (headers["if-none-match"] === ETag) return { status: 304, headers: { ETag } };
      return { status: 200, headers: { ETag, "Cache-Control": "max-age=60" }, body: article };
    })
    .on("PUT", "/articles/:id", (request) => {
      const mediaType = request.headers["content-type"]?.split(";")[0]?.trim().toLowerCase();
      if (mediaType !== "application/json") throw new HttpError(415, "send application/json");
      const article = find(request.params.id);
      const ifMatch = request.headers["if-match"];
      if (ifMatch !== undefined && ifMatch !== etagOf(article)) {
        throw new HttpError(412, "the article changed since you read it");
      }
      const saved = store.update(article, parseUpdate(readJson(request)));
      return { status: 200, headers: { ETag: etagOf(saved) }, body: saved };
    });
}
