import type { Finding } from "./finding.ts";

const METHODS = ["get", "put", "post", "delete", "options", "head", "patch", "trace"] as const;
const VERBS: ReadonlySet<string> = new Set(["get", "list", "fetch", "create", "add", "update", "delete", "remove"]);
const PROBLEM_JSON = "application/problem+json";

/** The parts of an OpenAPI document that the rules read. Anything can be missing. */
interface OpenApi {
  readonly openapi?: string;
  readonly info?: { readonly contact?: { readonly email?: string } };
  readonly security?: readonly unknown[];
  readonly paths?: Readonly<Record<string, PathItem>>;
  readonly components?: { readonly schemas?: Readonly<Record<string, { readonly properties?: object }>> };
}

type PathItem = { readonly parameters?: readonly Parameter[] } & {
  readonly [method in (typeof METHODS)[number]]?: Operation;
};

interface Parameter {
  readonly name?: string;
  readonly in?: string;
  readonly required?: boolean;
}

interface Operation {
  readonly operationId?: string;
  readonly parameters?: readonly Parameter[];
  readonly requestBody?: unknown;
  readonly security?: readonly unknown[];
  readonly responses?: Readonly<Record<string, { readonly content?: object }>>;
}

/**
 * Checks an OpenAPI document against the company's API style guide (see README.md): every finding,
 * sorted by pointer, then rule, then message.
 */
export function lint(text: string): Finding[] {
  const document: OpenApi = JSON.parse(text);
  const findings = [...checkRoot(document), ...checkSchemas(document)];
  const operationIds = new Set<string>();
  for (const [path, item] of Object.entries(document.paths ?? {})) {
    findings.push(...checkPath(path));
    for (const method of METHODS) {
      const operation = item[method];
      if (!operation) continue;
      const pointer = `/paths/${escape(path)}/${method}`;
      const parameters = [...(item.parameters ?? []), ...(operation.parameters ?? [])];
      findings.push(...checkParameters(path, pointer, parameters));
      findings.push(...checkOperation(document, method, pointer, operation, operationIds));
    }
  }
  return findings.sort(
    (a, b) => compare(a.pointer, b.pointer) || compare(a.rule, b.rule) || compare(a.message, b.message),
  );
}

function compare(a: string, b: string): number {
  return a < b ? -1 : a > b ? 1 : 0;
}

function* checkRoot({ openapi, info }: OpenApi): Generator<Finding> {
  if (!/^3\.[12]\.\d+$/.test(openapi ?? "")) {
    const message = `openapi must be 3.1.x or 3.2.x, got ${openapi ?? "nothing"}`;
    yield { rule: "openapi-version", pointer: "/openapi", message };
  }
  if (!info?.contact?.email?.trim()) {
    yield { rule: "info-contact", pointer: "/info", message: "info.contact.email is required" };
  }
}

function* checkPath(path: string): Generator<Finding> {
  const pointer = `/paths/${escape(path)}`;
  if (path !== "/" && path.endsWith("/")) {
    yield { rule: "path-kebab-case", pointer, message: "path ends with a slash" };
  }
  for (const segment of path.split("/").filter((part) => part !== "" && !part.startsWith("{"))) {
    if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(segment)) {
      yield { rule: "path-kebab-case", pointer, message: `segment ${segment} is not lowercase kebab-case` };
    }
    const [word = ""] = /^[a-z]+/.exec(segment) ?? [];
    if (VERBS.has(word)) {
      const message = `segment ${segment} starts with the verb ${word}: let the HTTP method say what happens`;
      yield { rule: "path-no-verbs", pointer, message };
    }
  }
}

function* checkParameters(path: string, pointer: string, parameters: readonly Parameter[]): Generator<Finding> {
  for (const [, name] of path.matchAll(/\{([^}]+)\}/g)) {
    const declared = parameters.some(
      (parameter) => parameter.name === name && parameter.in === "path" && parameter.required === true,
    );
    if (!declared) {
      const message = `path parameter ${name} is not declared as a required path parameter`;
      yield { rule: "path-params-defined", pointer, message };
    }
  }
}

function* checkOperation(
  document: OpenApi,
  method: string,
  pointer: string,
  { operationId, requestBody, security, responses = {} }: Operation,
  operationIds: Set<string>,
): Generator<Finding> {
  if (operationId === undefined) {
    yield { rule: "operation-id", pointer, message: "missing operationId" };
  } else if (operationIds.has(operationId)) {
    yield { rule: "operation-id", pointer, message: `duplicate operationId ${operationId}` };
  } else {
    operationIds.add(operationId);
  }
  if (method === "get" && requestBody !== undefined) {
    const message = "a GET must not have a request body";
    yield { rule: "no-get-body", pointer: `${pointer}/requestBody`, message };
  }
  if (security === undefined && !document.security?.length) {
    const message = "no security requirement: declare one, or security: [] for a public operation";
    yield { rule: "security-defined", pointer, message };
  }
  if (!Object.keys(responses).some((code) => /^2(\d\d|XX)$/.test(code))) {
    yield { rule: "success-response", pointer: `${pointer}/responses`, message: "no 2xx response" };
  }
  for (const [code, { content = {} }] of Object.entries(responses)) {
    const types = Object.keys(content);
    if (/^([45]|default$)/.test(code) && types.length > 0 && !types.includes(PROBLEM_JSON)) {
      const message = `error responses must use ${PROBLEM_JSON}`;
      yield { rule: "problem-json", pointer: `${pointer}/responses/${escape(code)}`, message };
    }
  }
}

function* checkSchemas({ components }: OpenApi): Generator<Finding> {
  for (const [name, { properties = {} }] of Object.entries(components?.schemas ?? {})) {
    for (const property of Object.keys(properties)) {
      if (/^[a-z][a-zA-Z0-9]*$/.test(property)) continue;
      const pointer = `/components/schemas/${escape(name)}/properties/${escape(property)}`;
      yield { rule: "schema-camel-case", pointer, message: `property ${property} is not camelCase` };
    }
  }
}

/** RFC 6901: "~" becomes "~0" and "/" becomes "~1". */
function escape(token: string): string {
  return token.replaceAll("~", "~0").replaceAll("/", "~1");
}
