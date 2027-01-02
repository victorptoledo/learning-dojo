"""Generate docs/tracks/<id>.md from content/ manifests. Run from the repository root."""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
OUT = ROOT / "docs" / "tracks"
OUT.mkdir(parents=True, exist_ok=True)

# Track-specific decisions (D087): number -> (tracks, one line). Full Portuguese text is archived.
DECISIONS = {
    "D020": (["java", "spring-boot", "backend"], "Java, Spring Boot and Backend tracks; Java 25, Spring Boot 4, katas on `dojo-java` (runner side in [D020](../adr/D020-java-runner-image.md))."),
    "D023": (["linux", "git"], "Linux katas are bash scripts tested by bats and ShellCheck on `dojo-linux`; Debian 13 is the reference ([ADR](../adr/D023-bash-katas-tested-with-bats.md))."),
    "D032": (["typescript", "nodejs"], "`dojo-node` links npm workspaces into `node_modules`, so the monorepo sidequest can import packages by name offline."),
    "D033": (["sql"], "SQL sidequests: buffer budgets and race tests with real sessions."),
    "D034": (["spring-boot"], "Spring Boot sidequests: four themes and load tests over real HTTP."),
    "D035": (["docker"], "Docker sidequests: four themes and the commands each stage runs."),
    "D036": (["linux"], "Linux sidequests: four themes and tests of real processes."),
    "D037": (["react"], "React sidequests: four themes, tested only through the rendered interface."),
    "D038": (["nodejs"], "Node.js sidequests: four themes, tested against real resources."),
    "D039": (["git"], "Git sidequests: four themes, checked against Git's own plumbing."),
    "D040": (["postgresql"], "PostgreSQL sidequests: four themes, tested with real sessions."),
    "D041": (["kubernetes"], "Kubernetes sidequests: four themes, tested without a cluster."),
    "D042": (["system-design"], "System Design sidequests: four themes with deterministic tests."),
    "D043": (["aws"], "AWS sidequests: four themes and the `dojo_aws.stack` template resolver."),
    "D044": (["devops"], "DevOps sidequests: four themes, tested with fake tools."),
    "D045": (["datastructures-and-algorithms"], "DSA sidequests: four themes, with cost checked by measured operation budgets."),
    "D048": (["system-design"], "Checkpoints 3 and 4 without new phases: an epoch-based failover store and a cell router."),
    "D049": (["computer-science"], "Checkpoints 3 and 4 without new phases: a model checker and a paged B+tree."),
    "D050": (["software-architect"], "Checkpoints 3 and 4 without new phases: a travel saga and strangling a pricing engine."),
    "D051": (["api-design"], "Checkpoints 3 and 4 without new phases: an exports API and the incidents of a billing API."),
    "D052": (["java"], "Checkpoints 3 and 4 without new phases. Superseded by D057 ([ADR](../adr/D052-java-checkpoints-3-and-4.md))."),
    "D053": (["spring-boot"], "Checkpoints 3 and 4 without new phases: an FX desk and invoices going to production."),
    "D054": (["sql"], "Checkpoints 3 and 4 without new phases: stock reservations and legacy billing."),
    "D055": (["docker"], "Checkpoints 3 and 4 without new phases: a release build with private dependencies and the catalogue launch day."),
    "D056": (["backend"], "Checkpoints 3 and 4 without new phases: a hardened statements API and checkout leaving the monolith."),
    "D057": (["java"], "Six phases: a new P4 The Java Platform (NIO.2, java.time, annotations and reflection); Mastery becomes P5."),
    "D058": (["nodejs"], "Checkpoints 3 and 4 without new phases: a job runner and a catalogue gateway."),
    "D059": (["typescript"], "Six phases: a new Iteration phase."),
    "D060": (["react"], "Checkpoints 3 and 4 without new phases: an issue tracker and a comment thread."),
    "D061": (["frontend"], "Checkpoints 3 and 4 without new phases: a product page and the cart on launch day."),
    "D062": (["full-stack"], "Checkpoints 3 and 4 without new phases: a live order tracker and splitting a name field without downtime."),
    "D063": (["linux"], "Checkpoints 3 and 4 without new phases: a go-live preflight and incident triage."),
    "D064": (["git"], "Checkpoints 3 and 4 without new phases: a release hotfix and a `pre-receive` hook."),
    "D065": (["devops"], "Checkpoints 3 and 4 without new phases: payments API readiness and a golden path."),
    "D066": (["kubernetes"], "Checkpoints 3 and 4 without new phases: a thumbnail worker in Helm and a Database operator."),
    "D067": (["aws"], "Checkpoints 3 and 4 without new phases: resilient backups and a Well-Architected review."),
    "D068": (["python"], "Six phases: a new The Standard Library at Work phase."),
    "D069": (["ai-engineer"], "Checkpoints 3 and 4 without new phases: a refunds copilot and a model migration."),
    "D070": (["prompt-engineering"], "Six phases: a new Context Engineering phase."),
    "D071": (["data-engineer"], "Checkpoints 3 and 4 without new phases: a lakehouse table and a governed data product."),
    "D072": (["postgresql"], "Checkpoints 3 and 4 without new phases: a clinic network and disaster recovery."),
    "D073": (["cpp"], "Six phases: a new Files, Time and Text phase."),
    "D074": (["cyber-security"], "Checkpoints 3 and 4 without new phases: a release gate and a post-incident review."),
    "D075": (["datastructures-and-algorithms"], "Six phases: a new Range Queries and Strings phase."),
    "D076": (["go"], "Six phases: a new The Standard Library phase."),
    "D077": (["rust"], "Six phases: a new Traits, Macros and Unsafe phase."),
    "D078": (["aws"], "In the `dojo-aws` IAM evaluator, a resource policy that names only the account delegates to the identity policy; a KMS key policy must always allow."),
    "D080": (["data-engineer"], "First cross-track sidequest: the daily sales pipeline (N1; Python and PostgreSQL)."),
    "D081": (["backend"], "The URL shortener in production is Backend N4, across three images (Go service, Docker image, Kubernetes manifests)."),
    "D082": (["cyber-security"], "The secrets scanner is Cyber Security N2, across two images (Python scanner, bash Git hook)."),
    "D095": (["networking"], "Networking is a concept track with every kata in Python on `dojo-python`: protocols and tables are modelled in memory, and only sidequests open sockets, on the loopback interface. It leaves packet paths to Computer Science and attacks to Cyber Security."),
    "D083": (["prompt-engineering", "ai-engineer", "computer-science", "frontend", "api-design", "software-architect", "full-stack", "design-patterns"], "First sidequest (N1) of the eight tracks that had none; themes that repeated a kata were swapped ([rule](../adr/D083-sidequests-never-repeat-a-kata.md))."),
    "D084": (["backend", "data-engineer", "prompt-engineering", "computer-science", "design-patterns", "api-design", "software-architect", "ai-engineer", "full-stack"], "Backend completed and one N2 per track; themes that repeated katas were swapped."),
    "D094": (["observability"], "Observability is its own platform track; the two DevOps lessons stay as the introduction. Python katas build the mechanisms (registry, propagation, tail sampling), `dojo-devops` checks the configuration with promtool and amtool, and no kata needs a running backend."),
    "D079": (["design-patterns", "system-design", "datastructures-and-algorithms", "software-architect", "api-design", "backend"], "Every kata and checkpoint comes in five languages ([ADR](../adr/D079-katas-in-several-languages.md))."),
    "D029": (["rust"], "Pilot of practice katas: one per kata and checkpoint ([ADR](../adr/D029-practice-katas-on-request.md))."),
}
# A decision whose effect on one track needs its own words.
DECISIONS_BY_TRACK = {
    ("D079", "computer-science"): "Eight concept katas and checkpoints come in five languages; the ones in Rust and the ones about files stay in one ([ADR](../adr/D079-katas-in-several-languages.md)).",
}


def scalar(text, key):
    m = re.search(rf"^{key}:\s*(.+)$", text, re.M)
    if not m:
        return ""
    return m.group(1).strip().strip('"')


def inline(line, key):
    m = re.search(rf'{key}:\s*("([^"]*)"|[^,}}]+)', line)
    if not m:
        return ""
    return (m.group(2) if m.group(2) is not None else m.group(1)).strip()


def block_items(text, key):
    m = re.search(rf"^{key}:\s*\n((?:\s+-.*\n?)+)", text, re.M)
    return [l for l in m.group(1).splitlines() if l.strip().startswith("-")] if m else []


rows_index = []
for tdir in sorted((ROOT / "content" / "tracks").iterdir()):
    tmanifest = (tdir / "track.yaml").read_text(encoding="utf-8")
    tid = scalar(tmanifest, "id")
    name = scalar(tmanifest, "name")
    arch = scalar(tmanifest, "archetype")
    status = scalar(tmanifest, "status")
    desc = scalar(tmanifest, "description")
    phases = [(inline(l, "id"), inline(l, "dir"), inline(l, "title"), inline(l, "goal")) for l in block_items(tmanifest, "phases")]
    belts = [(inline(l, "name"), inline(l, "required_xp"), inline(l, "title")) for l in block_items(tmanifest, "belts")]

    phase_rows, images, total_xp = [], set(), 0
    n_nodes = n_lessons = n_katas = n_reviewed = 0
    for pid, pdir, ptitle, goal in phases:
        nodes = sorted((tdir / pdir).glob("*/node.yaml"))
        lessons = katas = 0
        cp = ""
        for nf in nodes:
            nt = nf.read_text(encoding="utf-8")
            kind = scalar(nt, "kind")
            xp = scalar(nt, "xp")
            total_xp += int(xp) if xp.isdigit() else 0
            n_reviewed += scalar(nt, "status") == "reviewed"
            images.update(re.findall(r"image:\s*(dojo-[\w-]+)", nt))
            if kind == "lesson":
                lessons += 1
            elif kind == "kata":
                katas += 1
            elif kind == "checkpoint":
                cp = f"{xp} XP"
        n_nodes += len(nodes)
        n_lessons += lessons
        n_katas += katas
        phase_rows.append(f"| {pid.upper()} {ptitle} | {goal} | {lessons} | {katas} | {cp or 'none'} |")

    sq_rows = []
    for sf in sorted((tdir / "sidequests").glob("*/sidequest.yaml")) if (tdir / "sidequests").exists() else []:
        st = sf.read_text(encoding="utf-8")
        reqs = re.search(r"^requires:\s*\[(.*)\]", st, re.M)
        req = ", ".join(r.strip().strip('"') for r in reqs.group(1).split(",")) if reqs else ""
        imgs = sorted(set(re.findall(r"image:\s*(dojo-[\w-]+)", st)))
        stages = len(re.findall(r"^\s+- \{ id:", st, re.M))
        mark = " (portfolio)" if re.search(r"^portfolio:", st, re.M) else ""
        sq_rows.append((int(scalar(st, "level") or 0), f"| N{scalar(st, 'level')} | {scalar(st, 'title')}{mark} | {stages} | `{req}` | {', '.join(imgs)} |"))
    sq_rows.sort()

    ver_rows = []
    for vf in sorted((tdir / "versions").glob("*/version.yaml")) if (tdir / "versions").exists() else []:
        vt = vf.read_text(encoding="utf-8")
        vnodes = len(list(vf.parent.glob("*/node.yaml")))
        until = scalar(vt, "support_until") or "-"
        ver_rows.append((scalar(vt, "released"), f"| {scalar(vt, 'name')} | `{scalar(vt, 'id')}` | {scalar(vt, 'support')} | {scalar(vt, 'released')} | {until} | {vnodes} |"))
    ver_rows.sort()

    decs = [(d, line) for d, (tracks, line) in DECISIONS.items() if tid in tracks]
    decs += [(d, line) for (d, track), line in DECISIONS_BY_TRACK.items() if track == tid]
    decs.sort()

    md = [f"# {name}", "", desc, ""]
    md += [f"- **Id:** `{tid}` · **Archetype:** `{arch}` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `{status}` ([D086](../adr/D086-reviewed-means-human-reviewed.md))",
           f"- **Size:** {len(phases)} phases, {n_nodes} nodes ({n_lessons} lessons, {n_katas} katas, {n_nodes - n_lessons - n_katas} checkpoints), {total_xp:,} XP; {n_reviewed} nodes marked `reviewed`",
           f"- **Runner images:** {', '.join(f'`{i}`' for i in sorted(images)) or 'none'} ([catalogue](../runner-images.md))",
           f"- **Content:** [`content/tracks/{tdir.name}/`](../../content/tracks/{tdir.name}/)", ""]
    md += ["## Phases", "", "| Phase | Goal | Lessons | Katas | Checkpoint |", "|---|---|---|---|---|"] + phase_rows + [""]
    md += ["## Belts", "", "| Belt | XP | Title |", "|---|---|---|"] + [f"| {b} | {x} | {t} |" for b, x, t in belts] + [""]
    if ver_rows:
        md += ["## Versions", "", f"{len(ver_rows)} version folders under `versions/`, oldest first. The phases teach the newest release; each folder covers what its release added and how to move on from it ([D091](../adr/D091-version-folders-in-language-tracks.md)).", "", "| Version | Id | Support | Released | Supported until | Nodes |", "|---|---|---|---|---|---|"] + [r for _, r in ver_rows] + [""]
    md += ["## Sidequests", ""]
    if sq_rows:
        md += [f"{len(sq_rows)}: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md))." + (" The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md))." if any("(portfolio)" in r for _, r in sq_rows) else ""), "", "| Level | Title | Stages | Requires | Images |", "|---|---|---|---|---|"] + [r for _, r in sq_rows] + [""]
    else:
        md += ["None yet.", ""]
    md += ["## Design decisions", ""]
    if decs:
        md += ["Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).", ""] + [f"- **{d}** {line}" for d, line in decs] + [""]
    else:
        md += ["No track-specific decision: the track follows the general rules in [docs/adr](../adr/README.md).", ""]
    md += ["---", "", "Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.", ""]
    (OUT / f"{tid}.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    rows_index.append(f"| [{name}]({tid}.md) | `{arch}` | `{status}` | {len(phases)} | {n_nodes} | {n_katas} | {len(sq_rows)} |")

idx = ["# Tracks", "", "One page per track: its phases, belts, sidequests and the decisions that shaped it. Pages are generated from `content/` by `python docs/tracks/generate.py .` (Python 3, no packages needed). Katas counts kata nodes; every checkpoint also has its own integration kata.", "",
       "| Track | Archetype | Status | Phases | Nodes | Katas | Sidequests |", "|---|---|---|---|---|---|---|"] + rows_index + [""]
(OUT / "README.md").write_text("\n".join(idx), encoding="utf-8", newline="\n")
print(len(rows_index), "tracks")
