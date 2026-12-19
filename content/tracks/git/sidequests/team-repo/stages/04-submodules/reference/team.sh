#!/usr/bin/env bash
# Usage: team.sh COMMAND REPO [ARGS] - the chores of a shared repository, done safely.
#   preview REPO SOURCE TARGET      what merging SOURCE into TARGET would do, changing nothing
#   backport REPO RELEASE COMMIT... cherry-picks fixes onto a release branch, all or nothing
#   unmerge REPO MERGE              reverts a merge on the current branch
#   reland REPO BRANCH              merges BRANCH again after its merge was reverted
#   bump REPO PATH REF              moves a submodule to a published commit and commits it
#   subcheck REPO                   reports submodules that are out of step
set -euo pipefail

die() {
    local code=$1
    shift
    echo "team: $*" >&2
    exit "$code"
}

repo_ok() {
    git -C "$1" rev-parse --git-dir > /dev/null 2>&1 || die 2 "$1 is not a git repository"
}

# commit_of REPO REV: the full id of the commit REV names, or exit 2.
commit_of() {
    git -C "$1" rev-parse --verify --quiet "$2^{commit}" || die 2 "unknown revision: $2"
}

subject() {
    git -C "$1" log -1 --format=%s "$2"
}

short() {
    git -C "$1" rev-parse --short "$2"
}

preview() {
    [ $# -eq 3 ] || die 2 "usage: team.sh preview REPO SOURCE TARGET"
    local repo=$1 source target base
    repo_ok "$repo"
    source=$(commit_of "$repo" "$2")
    target=$(commit_of "$repo" "$3")
    if git -C "$repo" merge-base --is-ancestor "$source" "$target"; then
        echo "up to date: $2 is already in $3"
        return 0
    fi
    if git -C "$repo" merge-base --is-ancestor "$target" "$source"; then
        echo "fast-forward: $3 can move to $2"
        return 0
    fi
    base=$(git -C "$repo" merge-base "$target" "$source") || die 2 "$2 and $3 have no common history"
    : "$base"
    local status=0 out
    out=$(mktemp)
    git -C "$repo" merge-tree --write-tree -z --name-only "$target" "$source" > "$out" || status=$?
    [ "$status" -le 1 ] || die 2 "git merge-tree failed"
    if [ "$status" -eq 0 ]; then
        rm -f "$out"
        echo "clean: $2 merges into $3 without conflicts"
        return 0
    fi
    # After the tree and the conflicted names comes an empty field, then one record per
    # message: the number of paths, the paths, the type, the message.
    local -a fields=()
    while IFS= read -r -d '' field; do
        fields+=("$field")
    done < "$out"
    rm -f "$out"
    local i=1
    while [ "$i" -lt "${#fields[@]}" ] && [ -n "${fields[$i]}" ]; do
        i=$((i + 1))
    done
    i=$((i + 1))
    local lines=() n paths message
    while [ "$i" -lt "${#fields[@]}" ] && [ -n "${fields[$i]}" ]; do
        n=${fields[$i]}
        paths=("${fields[@]:$((i + 1)):$n}")
        message=${fields[$((i + 2 + n))]}
        i=$((i + n + 3))
        # The message names the kind of conflict: "CONFLICT (add/add): Merge conflict in ...".
        if [[ $message =~ ^CONFLICT\ \(([^\)]+)\): ]]; then
            lines+=("conflict ${BASH_REMATCH[1]} ${paths[*]}")
        fi
    done
    printf '%s\n' "${lines[@]}" | LC_ALL=C sort -k3 -k2 | uniq
    return 1
}

backport() {
    [ $# -ge 3 ] || die 2 "usage: team.sh backport REPO RELEASE COMMIT..."
    local repo=$1 release=$2
    shift 2
    repo_ok "$repo"
    git -C "$repo" show-ref --verify --quiet "refs/heads/$release" || die 2 "no branch $release"
    if git -C "$repo" worktree list --porcelain | grep -qx "branch refs/heads/$release"; then
        die 2 "$release is checked out: switch away from it first"
    fi
    local start commits=() c
    start=$(git -C "$repo" rev-parse "refs/heads/$release")
    for c in "$@"; do
        c=$(commit_of "$repo" "$c")
        [ "$(git -C "$repo" rev-list --no-walk --count --min-parents=2 "$c")" -eq 0 ] ||
            die 2 "$(short "$repo" "$c") is a merge: backport the commits it brings instead"
        git -C "$repo" rev-parse --verify --quiet "$c^" > /dev/null ||
            die 2 "$(short "$repo" "$c") is a root commit"
        commits+=("$c")
    done
    local tree
    tree=$(mktemp -d)
    # The release branch is built in a worktree of its own: the user's checkout never moves.
    git -C "$repo" worktree add --quiet --detach "$tree/w" "$start"
    local picked=0 skipped=0 report=()
    for c in "${commits[@]}"; do
        if git -C "$repo" merge-base --is-ancestor "$c" "$start" ||
            git -C "$tree/w" cherry HEAD "$c" "$c^" | grep -q '^-'; then
            report+=("skip $(short "$repo" "$c") $(subject "$repo" "$c") (already on $release)")
            skipped=$((skipped + 1))
            continue
        fi
        if ! git -C "$tree/w" cherry-pick -x "$c" > /dev/null 2>&1; then
            local files
            files=$(git -C "$tree/w" diff --name-only --diff-filter=U | tr '\n' ' ')
            git -C "$tree/w" cherry-pick --abort > /dev/null 2>&1 || true
            git -C "$repo" worktree remove --force "$tree/w"
            rm -rf "$tree"
            echo "team: $(short "$repo" "$c") $(subject "$repo" "$c") conflicts on $release: ${files% }" >&2
            echo "team: nothing was changed; backport it by hand" >&2
            exit 1
        fi
        report+=("pick $(short "$repo" "$c") $(subject "$repo" "$c")")
        picked=$((picked + 1))
    done
    local new
    new=$(git -C "$tree/w" rev-parse HEAD)
    git -C "$repo" worktree remove --force "$tree/w"
    rm -rf "$tree"
    # Only if nobody moved the branch meanwhile.
    git -C "$repo" update-ref -m "backport: $picked picked" "refs/heads/$release" "$new" "$start"
    printf '%s\n' "${report[@]}"
    echo "$release: $picked picked, $skipped skipped"
}

clean_checkout() {
    local repo=$1
    git -C "$repo" symbolic-ref -q HEAD > /dev/null || die 2 "HEAD is detached: check out a branch"
    [ -z "$(git -C "$repo" status --porcelain --untracked-files=no)" ] ||
        die 2 "uncommitted changes: commit or stash them first"
}

unmerge() {
    [ $# -eq 2 ] || die 2 "usage: team.sh unmerge REPO MERGE"
    local repo=$1 merge
    repo_ok "$repo"
    merge=$(commit_of "$repo" "$2")
    clean_checkout "$repo"
    [ "$(git -C "$repo" rev-list --no-walk --count --min-parents=2 "$merge")" -eq 1 ] ||
        die 2 "$(short "$repo" "$merge") is not a merge"
    git -C "$repo" merge-base --is-ancestor "$merge" HEAD || die 2 "$(short "$repo" "$merge") is not on the current branch"
    # Parent 1 is the branch the merge happened on: keep it, drop what the second parent brought.
    git -C "$repo" revert --no-edit -m 1 "$merge" > /dev/null 2>&1 || {
        git -C "$repo" revert --abort > /dev/null 2>&1 || true
        die 1 "the revert conflicts with later changes; nothing was changed"
    }
    echo "reverted $(short "$repo" "$merge"): $(subject "$repo" HEAD)"
}

reland() {
    [ $# -eq 2 ] || die 2 "usage: team.sh reland REPO BRANCH"
    local repo=$1 branch start
    repo_ok "$repo"
    branch=$(commit_of "$repo" "$2")
    clean_checkout "$repo"
    start=$(git -C "$repo" rev-parse HEAD)
    # The reverts on this branch of merges that brought in commits of BRANCH, newest first.
    local rev merge reverts=()
    while read -r rev; do
        merge=$(git -C "$repo" log -1 --format=%B "$rev" | sed -n 's/^This reverts commit \([0-9a-f]\{40\}\)[.,].*/\1/p' | head -1)
        [ -n "$merge" ] || continue
        [ "$(git -C "$repo" rev-list --no-walk --count --min-parents=2 "$merge" 2> /dev/null)" = 1 ] || continue
        git -C "$repo" merge-base --is-ancestor "$merge^2" "$branch" || continue
        # Skip a revert that was itself reverted already.
        if git -C "$repo" log --format=%B "$rev..HEAD" | grep -q "^This reverts commit $rev\."; then
            continue
        fi
        reverts+=("$rev")
    done < <(git -C "$repo" log --format=%H --grep='^This reverts commit ' HEAD)
    for rev in "${reverts[@]}"; do
        if ! git -C "$repo" revert --no-edit "$rev" > /dev/null 2>&1; then
            git -C "$repo" revert --abort > /dev/null 2>&1 || true
            git -C "$repo" reset -q --hard "$start"
            die 1 "reverting $(short "$repo" "$rev") conflicts; nothing was changed"
        fi
        echo "restored $(short "$repo" "$rev"): $(subject "$repo" HEAD)"
    done
    if git -C "$repo" merge-base --is-ancestor "$branch" HEAD; then
        echo "nothing more to merge from $2"
        return 0
    fi
    if ! git -C "$repo" merge --no-ff --no-edit "$2" > /dev/null 2>&1; then
        git -C "$repo" merge --abort > /dev/null 2>&1 || true
        git -C "$repo" reset -q --hard "$start"
        die 1 "merging $2 conflicts; nothing was changed"
    fi
    echo "merged $2: $(subject "$repo" HEAD)"
}

# The submodule paths of REPO's .gitmodules, one per line.
submodules() {
    [ -f "$1/.gitmodules" ] || return 0
    git -C "$1" config -f .gitmodules --get-regexp '^submodule\..*\.path$' | cut -d' ' -f2-
}

bump() {
    [ $# -eq 3 ] || die 2 "usage: team.sh bump REPO PATH REF"
    local repo=$1 path=${2%/} ref=$3 commit
    repo_ok "$repo"
    submodules "$repo" | grep -qxF "$path" || die 2 "$path is not a submodule"
    [ -e "$repo/$path/.git" ] || die 2 "$path is not initialised: git submodule update --init $path"
    [ -z "$(git -C "$repo" diff --cached --name-only)" ] || die 2 "staged changes: commit them first"
    git -C "$repo/$path" fetch --quiet --tags origin
    commit=$(git -C "$repo/$path" rev-parse --verify --quiet "refs/tags/$ref^{commit}" ||
        git -C "$repo/$path" rev-parse --verify --quiet "refs/remotes/origin/$ref^{commit}" ||
        git -C "$repo/$path" rev-parse --verify --quiet "$ref^{commit}") || die 2 "$path has no $ref"
    # A commit only this machine has would break every other clone: it must be on the remote.
    [ -n "$(git -C "$repo/$path" for-each-ref --contains "$commit" refs/remotes/origin refs/tags)" ] ||
        die 2 "$(git -C "$repo/$path" rev-parse --short "$commit") is not published on $path's remote"
    if [ "$(git -C "$repo" ls-tree HEAD -- "$path" | awk '{print $3}')" = "$commit" ]; then
        echo "$path is already at $ref"
        return 0
    fi
    git -C "$repo/$path" checkout --quiet --detach "$commit"
    git -C "$repo" add -- "$path"
    git -C "$repo" commit --quiet -m "Bump $path to $ref ($(git -C "$repo/$path" rev-parse --short "$commit"))" -- "$path"
    subject "$repo" HEAD
}

subcheck() {
    [ $# -eq 1 ] || die 2 "usage: team.sh subcheck REPO"
    local repo=$1 path recorded current state bad=0
    repo_ok "$repo"
    while IFS= read -r path; do
        recorded=$(git -C "$repo" ls-tree HEAD -- "$path" | awk '{print $3}')
        if [ -z "$recorded" ]; then
            state="missing from HEAD"
        elif [ ! -e "$repo/$path/.git" ]; then
            state="not initialised"
        else
            current=$(git -C "$repo/$path" rev-parse HEAD)
            if [ "$current" != "$recorded" ]; then
                state="checked out $(git -C "$repo/$path" rev-parse --short "$current"), HEAD records $(git -C "$repo/$path" rev-parse --short "$recorded" 2> /dev/null || echo "${recorded:0:7}")"
            elif [ -z "$(git -C "$repo/$path" for-each-ref --contains "$recorded" refs/remotes/origin refs/tags)" ]; then
                state="records an unpublished commit"
            else
                state="ok"
            fi
        fi
        [ "$state" = ok ] || bad=1
        echo "$path: $state"
    done < <(submodules "$repo" | LC_ALL=C sort)
    return "$bad"
}

[ $# -ge 1 ] || die 2 "usage: team.sh COMMAND REPO [ARGS]"
command=$1
shift
case $command in
    preview) preview "$@" ;;
    backport) backport "$@" ;;
    unmerge) unmerge "$@" ;;
    reland) reland "$@" ;;
    bump) bump "$@" ;;
    subcheck) subcheck "$@" ;;
    *) die 2 "unknown command: $command" ;;
esac
