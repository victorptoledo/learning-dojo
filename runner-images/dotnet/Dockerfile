# Image that checks C# katas offline: the .NET 10 SDK builds the kata as one xUnit v3 test
# project and DojoReport prints the results in the `cargo test` format the dojo reads.
# The packages are restored once, here, so a check never needs the network (D079). A kata whose
# Dojo.csproj uses the web SDK is built with Dojo.Web.csproj: ASP.NET Core, its test server and SQLite.
FROM mcr.microsoft.com/dotnet/sdk:10.0@sha256:20ea3ff66cb468380b277c332b64cf816a385e44179a11f43fbd9385de4b0f60

ENV NUGET_PACKAGES=/opt/dojo/nuget \
    DOTNET_CLI_TELEMETRY_OPTOUT=1 \
    DOTNET_NOLOGO=1 \
    DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1 \
    DOTNET_GENERATE_ASPNET_CERTIFICATE=false \
    MSBUILDDISABLENODEREUSE=1 \
    TZ=UTC

COPY Dojo.csproj Dojo.Web.csproj check.sh /opt/dojo/
COPY report /opt/dojo/report-src

# Restore the packages of both kata projects, warm the build once, and compile the converter.
RUN mkdir /opt/dojo/warm \
    && cp /opt/dojo/Dojo.csproj /opt/dojo/warm/ \
    && printf 'using Xunit;\npublic class Warm { [Fact] public void Ok() => Assert.True(true); }\n' > /opt/dojo/warm/Warm.cs \
    && cd /opt/dojo/warm && dotnet build -nologo -v q \
    && rm -rf bin obj && cp /opt/dojo/Dojo.Web.csproj Dojo.csproj && dotnet build -nologo -v q \
    && dotnet publish /opt/dojo/report-src -c Release -o /opt/dojo/report -nologo -v q \
    && rm -rf /opt/dojo/warm /opt/dojo/report-src \
    && chmod -R a+rX /opt/dojo \
    && chmod 755 /opt/dojo/check.sh \
    && useradd --create-home --uid 10001 dojo \
    && mkdir /target \
    && chown dojo /target

# Copied after the restore: it clears every package source, so checks stay offline.
COPY nuget.config /opt/dojo/

USER dojo
ENV HOME=/home/dojo DOTNET_CLI_HOME=/home/dojo
WORKDIR /work

CMD ["/opt/dojo/check.sh"]
