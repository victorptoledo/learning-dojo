/** The key of the package that `from` gets when it imports `name`, or null. */
export function resolve(lock, from, name) {
  let base = from;
  while (true) {
    const key = `${base === "" ? "" : `${base}/`}node_modules/${name}`;
    if (lock.packages[key]) return key;
    if (base === "") return null;
    const cut = base.lastIndexOf("node_modules/");
    base = base.slice(0, Math.max(0, cut - 1));
  }
}

const nameOf = (key) => key.slice(key.lastIndexOf("node_modules/") + "node_modules/".length);

/** Every way from the project to a copy of `name`, as lists of "name@version". */
export function why(lock, name) {
  const ways = [];
  const visit = (key, path) => {
    const { dependencies = {}, devDependencies = {} } = lock.packages[key];
    const wanted = new Set(Object.keys(key === "" ? { ...dependencies, ...devDependencies } : dependencies));
    for (const dependency of wanted) {
      const next = resolve(lock, key, dependency);
      if (next === null || path.includes(next)) continue;
      if (dependency === name) ways.push([...path, next]);
      else visit(next, [...path, next]);
    }
  };
  visit("", []);
  const text = (way) => way.join(" > ");
  return ways
    .map((way) => way.map((key) => `${nameOf(key)}@${lock.packages[key].version}`))
    .sort((a, b) => (text(a) < text(b) ? -1 : 1));
}
