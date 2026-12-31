#!/bin/bash
# Checks a C# kata in /work: builds the learner's .cs files with the visible and grading
# tests (staged in /work/tests) as one xUnit v3 project, runs it, and prints the result in
# `cargo test` format. Structure tests read the learner's sources from $DOJO_KATA_DIR.
set -u

out=/target
kata="$out/kata"
# Keep obj/ (restore assets) between checks; everything else is copied fresh.
mkdir -p "$kata"
find "$kata" -mindepth 1 -maxdepth 1 ! -name obj ! -name bin -exec rm -rf {} +
# The learner's own bin/ and obj/ (from a local `dotnet test`) are never copied: their paths
# belong to another machine.
(cd /work && tar cf - --exclude=./bin --exclude=./obj .) | (cd "$kata" && tar xf -)
rm -rf "$kata/bin"
cd "$kata" || exit 1

if ! find . -name '*.cs' -not -path './tests/*' -not -path './obj/*' | grep -q .; then
    echo "error: no .cs files found in the kata folder"
    exit 1
fi

# The image's project and package sources, whatever the kata folder holds. Only the SDK that the
# kata's project names is looked at: the web SDK selects the project with ASP.NET Core.
project=Dojo.csproj
grep -qs 'Sdk="Microsoft.NET.Sdk.Web"' Dojo.csproj && project=Dojo.Web.csproj
cp "/opt/dojo/$project" "$kata/Dojo.csproj"
cp /opt/dojo/nuget.config "$kata/"
find . -maxdepth 1 -name '*.csproj' ! -name Dojo.csproj -delete

if ! dotnet build -nologo -v q -clp:NoSummary -p:UseSharedCompilation=false \
        -p:TreatWarningsAsErrors=false > "$out/build.log" 2>&1; then
    echo "error: the code does not compile"
    grep -E ': error ' "$out/build.log" | sed -E "s#^$kata/##; s# \[[^]]*\.csproj\]\$##" | sort -u | head -40
    exit 1
fi

export DOJO_KATA_DIR="$kata"
./bin/Debug/net10.0/Dojo -noLogo -noColor -xml "$out/results.xml" > "$out/xunit.log" 2>&1

dotnet /opt/dojo/report/DojoReport.dll "$out/results.xml"
status=$?
if [ "$status" -eq 2 ]; then
    echo "error: no tests ran"
    head -40 "$out/xunit.log"
fi
exit "$status"
