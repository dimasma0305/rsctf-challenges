# Repository manifest reference

This page describes the configuration that the current rsctf Repository
Bindings importer actually consumes. The manifests under `challenges/` are
complete, importable examples; copy the closest one and change only what your
challenge needs. For directory ownership and minimal package layouts by challenge type,
use the [challenge authoring contract](authoring-contract.md).

## Repository layout

One `.gzevent` creates one game and owns every `challenge.yaml` or `challenge.yml` below
its directory. This repository adopts the following readable authoring convention:

```text
challenges/AD/<category>/<challenge>/challenge.yaml
challenges/Koth/<category>/<challenge>/challenge.yaml
challenges/Jeopardy/<category>/<challenge>/challenge.yaml
```

The category directory must be one of `Misc`, `Crypto`, `Pwn`, `Web`,
`Reverse`, `Blockchain`, `Forensics`, `Hardware`, `Mobile`, `PPC`, `AI`,
`Pentest`, or `OSINT`.

`Reverse` is the RSCTF name for reversing. Category folders containing only
`.gitkeep` are ready for new packages. Repository Bindings imports a package
when you add its `challenge.yaml`.

## Event manifest

Event settings seed a game only on its first import. A rescan preserves later
game-level edits made in Admin and updates challenges in place by binding-relative
manifest path. See [rescan behavior](importing.md#rescans-preserve-challenge-identity).

| `.gzevent` key | Default | Notes |
| --- | --- | --- |
| `title` | required | Must be non-empty; give every imported event a stable, unique title |
| `start` | import time + 1 day | ISO-8601 timestamp |
| `end` | import time + 30 days | ISO-8601 timestamp |
| `hidden` | `false` | Use `true` until review and staging are complete |
| `summary`, `content` | empty | Player-facing Markdown content |
| `acceptWithoutReview` | `false` | Whether new team joins are accepted automatically |
| `inviteCode` | absent | Optional event join code |
| `teamMemberCountLimit` | `0` | `0` means the normal unlimited/default behavior |
| `containerCountLimit` | `3` | Per-team normal-container limit |
| `practiceMode` | `true` | Allows supported post-event practice behavior |
| `writeupRequired` | `false` | Require a writeup submission |
| `writeupDeadline` | import time + 30 days | ISO-8601 timestamp |
| `writeupNote` | empty | Writeup instructions |
| `bloodBonus` | platform packed default | Internal packed value; configure percentages in Admin |

`poster` and `organizations` are accepted by the parser but are not currently
applied when the game is created. Do not rely on them in a repository template.

The event-wide `ad:` block supports:

| Key | Purpose |
| --- | --- |
| `tickSeconds` | Round cadence |
| `flagLifetimeTicks` | Number of rounds a flag remains valid (`1..50`) |
| `warmupSeconds` | Delay before round/scoring activity starts |
| `resetCooldownMinutes` | Cooldown between managed-service resets |
| `allowSnapshotDownload` | Allow managed-service snapshot downloads |
| `snapshotRetentionDays` | Persisted, but not currently read by runtime behavior |
| `getflagWindowFraction` | Persisted, but not currently read by runtime behavior |
| `minGracePeriodSeconds` | Persisted, but not currently read by runtime behavior |

See [`.gzevent`](../.gzevent) for a safe staging configuration.

## Common challenge keys

| Key | Default | Notes |
| --- | --- | --- |
| `name` | required | Display name |
| `author` | absent | Rendered above the description |
| `description` | empty | Markdown/HTML challenge text |
| `type` | required | A supported type shown in the copyable-examples table below |
| `category` | inferred/`Misc` | Explicit category should match its directory |
| `scoreCurve` | `Standard` on creation; existing selection on rescan | Jeopardy only: `Standard`, `Linear`, or `Logarithmic`; supported since rsctf v0.1.148 |
| `minScoreRate` | `0.01` | Dynamic-score floor: 10 points from the default 1000, validated in `0..1` |
| `difficulty` | `5` | Positive dynamic-score decay factor |
| `submissionLimit` | `0` | `0` means no explicit attempt limit |
| `hints` | absent | String list |
| `flags` | absent | Static flag rows for attachment/container challenges; imported `DynamicAttachment` rows are not yet assigned per team; do not use for A&D or KotH |
| `flagTemplate` | absent | Flag generator for `DynamicContainer`; do not set it for A&D, whose engine issues fixed canonical round flags |
| `provide` | `dist/` convention | Attachment file or directory relative to the manifest |
| `disableBloodBonus` | `false` | Disable first-solve bonuses for this challenge |
| `ignore` | `false` | `true` prevents creation and is rejected by this catalog validator |
| `variantMode` | `Disabled` | `PerParticipation` asks rsctf to derive one deterministic variant per accepted participation before the event |
| `variantGeneratorImage` | absent | Optional registry fallback ending in `@sha256:<64 lowercase hex>`; omit when `generator/Dockerfile` is present |
| `variantGeneratorDigest` | absent | Matching digest for the registry fallback; supply both image fields or neither |
| `solveReceiptMode` | `Disabled` | `Optional` accepts a trusted proof when supplied; `Required` rejects solves without one |
| `receiptVerifierIdentity` | absent | Stable verifier name recorded in solve receipts; required with `Optional` or `Required` |

The examples omit `minScoreRate`, `difficulty`, and `submissionLimit` so rsctf owns
their defaults. Add a key only when the event deliberately overrides that setting.
These fields do not apply to Attack & Defense or King of the Hill, whose scores come
from their mode-specific engines.

Validate authored overrides with `rsctf challenge check`: unlike the compatibility
importer, the offline CLI reports unknown keys so a typo cannot silently turn into an
omitted setting. It also rejects non-finite/out-of-range scoring values and negative
submission limits rather than accepting a different effective policy.

### Jeopardy score curves

Use rsctf v0.1.148 or newer for both validation and import. The
[static handout](../challenges/Jeopardy/Misc/static-handout/challenge.yaml)
shows the optional field as a comment, as do all Jeopardy examples:

```yaml
# scoreCurve: Standard
```

All examples use `Standard` exponential decay on first import. To select a curve
explicitly, uncomment the line and keep `Standard` or choose `Linear` or
`Logarithmic`. Names are case-sensitive. `minScoreRate` controls the floor
and `difficulty` controls decay; the example leaves their platform defaults intact.
These curves do not change A&D or KotH scoring.

The compatibility key `ScoreCurve` is also accepted. Use only one spelling;
exports always write `scoreCurve`, including an explicit `Standard` selection.
Invalid values fail validation and import. Omitting the field or setting it to
`null` uses `Standard` for a new challenge and preserves an existing curve,
including an Admin selection. To reset an existing curve before scoring is locked,
write `scoreCurve: Standard` explicitly.

Choose the curve before the event starts. Once the event starts or the challenge
has submission/solve history, a rescan preserves locked scoring and reports a
requested curve change as a deferred grading update.

Do not add `value` or `originalScore`: new imported challenges start at 1000 points;
those keys are not supported. Other unsupported keys include `deadline`,
`networkMode`, `isEnabled`, and `adScoringWeight`. The compatibility importer ignores
unknown keys, while `rsctf challenge check` rejects them. Before v0.1.148,
`scoreCurve` was also unknown, so upgrade before copying this example.

### Provenance policy

With `variantMode: PerParticipation`, omit both image fields and include a
regular `generator/Dockerfile`; a trusted scan builds and checks it
automatically. Supplying exactly one image field is invalid. Explicit matching
image and digest fields remain the fallback for deployments that cannot share
a trusted Docker daemon. When every provenance key and the generator directory
are omitted, Repository Bindings preserves policy set in Admin. Provenance is
currently Jeopardy-only and becomes immutable when the event starts. A variant
generator may derive only the participation's flag, content, and hints; it does
not create or replace attachment files. Configure
`RSCTF_EVENT_VPN_CREDENTIAL_KEY` before generation.
Any enabled receipt mode additionally needs
`RSCTF_SOLVE_RECEIPT_ISSUER_TOKEN` on the control surface. See
[`provenance.md`](provenance.md) for the runtime contract and automation calls.

## Attachment packaging

`provide` is relative to the directory containing `challenge.yaml`:

- A single file is attached as-is.
- A directory containing one file attaches that file as-is.
- A directory containing multiple files is packaged as a ZIP.
- If `provide` is omitted, rsctf looks for a `dist/` directory; these examples name
  the path explicitly so the delivery contract is obvious.
- Absolute paths, `..` traversal, and symlinks outside the package are rejected.

Treat `dist/` as the exact player handout. It must not contain a real flag, private
writeup, intended solver, repository history, organizer notes, or source unless source
is intentionally part of the public challenge contract.

## Container block

`StaticContainer`, `DynamicContainer`, `AttackDefense`, and `KingOfTheHill` use
`container:`:

| Key | Behavior |
| --- | --- |
| `containerImage` | Omit to build `src/Dockerfile` (then package-root `Dockerfile`); a concrete reference switches to registry pull/pin behavior |
| `runtimeProfile` | Optional administrator-configured profile ID (rsctf v0.1.151+); omitted for the default Docker examples; `null` explicitly resets a saved selection to the deployment default |
| `flagTemplate` | Container-local `DynamicContainer` override; omit it for A&D and KotH |
| `memoryLimit` | Memory limit in MiB; defaults to 64 for Jeopardy/KotH and 256 for managed A&D |
| `cpuCount` | Backend-specific CPU limit; use `1` for the portable examples |
| `storageLimit` | Persisted, but not currently enforced by the runtime |
| `exposePort` | Service port inside the challenge container |
| `enableTrafficCapture` | Effective only for platform-hosted A&D services today; omit it elsewhere |
| `enableSharedContainer` | Effective only for `StaticContainer`; all teams share one instance |

This repository deliberately omits every `containerImage`, so Repository
Bindings builds the checked-in source. Local archive builds require the Docker
backend and one daemon shared by the builder and container owner. Kubernetes or
independent node-local daemons need a prebuilt immutable registry image instead.

### Docker, Kubernetes and MicroVM selection

Docker remains the default for these examples. Keep `RSCTF_CONTAINER_BACKEND=docker`
on the deployment that builds and runs their source images. All optional profile
lines stay commented, so copying an example does not opt into Kubernetes or a VM:

```yaml
container:
  # runtimeProfile: docker
  # runtimeProfile: kubernetes
  # runtimeProfile: microvm
  # containerImage: ghcr.io/your-org/challenge@sha256:<64-hex-digest>
  memoryLimit: 256
  cpuCount: 1
  exposePort: 8080
```

To opt in, uncomment exactly one `runtimeProfile` line and set `containerImage`
to your published immutable registry digest. IDs must match the deployment's
`RSCTF_RUNTIME_PROFILES` configuration; they are not arbitrary runtime commands.
The administrator configures `docker` for Docker, `kubernetes` for ordinary Pods,
and `microvm` for Kubernetes with a Kata RuntimeClass. MicroVM nodes need KVM and
Kata installed; a YAML selection does not install either. See the platform's
[runtime profile setup](https://github.com/dimasma0305/rsctf/blob/main/docs/deploy/runtime-profiles.md).

On first import, omission uses the deployment default (Docker here). On rescan,
omission preserves the saved profile, including an Admin selection. Use
`runtimeProfile: null` to return a disabled challenge to the deployment default.
Unknown profile IDs fail import. Repository push-back and game archives retain
the selected profile.

Rescans preserve enabled runtime definitions and report a requested switch as
deferred. To move a live challenge, use the Admin runtime selector and explicit
**Save and replace instances** confirmation. Replacement loses writable instance
files, preserves scores and submissions, and routes cleanup through the original
runtime. A&D/KotH switches are locked after official scoring begins; their selected
backend must also match the deployment's VPN backend when VPN is enabled.
Disable Docker-only packet capture before selecting Kubernetes or MicroVM.
Profiles do not apply to attachment challenges, BYOC services or aggregate worker
definitions.

Every long-running example image includes a Docker `HEALTHCHECK` against its normal
service protocol. This helps local Docker and CI detect a process that is running but
not responding. It does not replace an A&D/KotH checker, and Kubernetes does not use
Dockerfile health checks; validate those runtimes through their actual backend too.

## A&D and KotH block

`AttackDefense` and `KingOfTheHill` use `ad:`:

| Key | Import default | Behavior |
| --- | --- | --- |
| `checkerImage` | absent | Omit it; concrete checker-container references are rejected, while an adjacent `checker/run.py` entry point and its sibling source files are prepared automatically |
| `allowEgress` | `false` | Controls outbound networking for platform-managed A&D and KotH containers, not checker or BYOC-host egress; this repository sets it to `true` explicitly so copied managed challenges can reach the internet |
| `allowSelfReset` | `true` | Player reset for managed A&D; unavailable for BYOC |
| `sshRequiresFlag` | `false` | Persisted but not currently enforced by SSH authorization; omit it from runnable templates |
| `selfHosted` | `false` | `true` selects BYOC and is valid only for `AttackDefense` |
| `zipPatch` | `false` | Allows ZIP revisions for hosted A&D |
| `allowStarterDownload` | `false` | Allows eligible hosted A&D teams to download the starter and SSH recovery ZIPs during the game |

Put a `checker/` directory beside every A&D or KotH manifest. Copy the complete
directory from the closest example: `lib.py` supplies the protocol-neutral
contexts, verdicts, `@checker` registry, and `run_ad_checker()` /
`run_koth_checker()` entry points; the legacy `@ad_checker` and `@koth_checker`
wrappers remain available. `run.py` owns the challenge protocol and assertions.
An optional `requirements.txt` beside `run.py` may contain only simple, exactly
pinned PyPI packages such as
`pwntools==4.15.0`; URLs, local paths, editable installs, pip options, and
unpinned or ranged versions are rejected. Repository Bindings installs these
packages and their dependencies into the immutable checker environment using
wheels only, so preparation fails when a compatible wheel cannot be resolved.

The managed Pwn example demonstrates a newline-framed raw TCP checker using
`pwntools==4.15.0`; the self-hosted Web example uses `httpx==0.28.1`; KotH keeps
its standard-library HTTP implementation and needs no requirements. Dependency
resolution requires PyPI access during a trusted repository scan or admin
approval. Review the repository commit and package pins before preparing them.
See [`checkers.md`](checkers.md).

A&D flags are not authored in the manifest. The engine creates one canonical
`flag{<32 URL-safe characters>}` value per service and round, delivers it through the
managed or BYOC flag-file path, and supplies the same value to the checker.

The examples register focused checks whose execution order is cryptographically
and independently shuffled for each checker process. A fresh shuffle may repeat
an earlier order. Every registered function is attempted once; none is randomly
skipped, and source-registration order is not execution order.
Failures do not skip later checks; the final priority is InternalError, Offline,
Mumble, then OK.
The A&D suite as a whole must cover full service health and the current flag.
Checks must be read-only and order-independent. Order and fingerprint variation
is only defense-in-depth: it does not hide the checker source IP or by itself
prevent source-IP allowlisting.

Use these two A&D examples to compare the hosting modes:

```yaml
# Platform-hosted: rsctf launches one service container per accepted team.
ad:
  allowEgress: true
  allowSelfReset: true
  selfHosted: false
```

```yaml
# Self-hosted/BYOC: each team runs the downloaded service behind a relay.
ad:
  selfHosted: true
```

For KotH, use only settings that affect the platform-owned hill:

```yaml
ad:
  allowEgress: true
```

The repository manifest does not contain a reporter secret or claim-source switch. For a
Leaderboard hill, import the ordinary `KingOfTheHill` manifest, configure rsctf's private
reporter callback origin, then choose **Enable Leaderboard** in the A&D / KotH operator view
before official scoring starts. rsctf injects a lifecycle-bound credential and exact URLs
into the replacement managed target. Reporter code belongs beside authoritative gameplay
state in `src/` and submits bounded native evidence, never scores. See
[Managed Leaderboard KotH reporting](koth-reporting.md).

Even in BYOC mode, keep a local `src/Dockerfile`: rsctf builds it during import
and streams the immutable challenge-service image to authorized teams. The BYOC
tunnel must be routed to a network-capable rsctf role. The generated bundle also
uses the separately configured BYOC relay-agent image; mirror that platform
dependency and all base images for a completely Docker-Hub-free deployment.

## Copyable examples

| Type/mode | Example |
| --- | --- |
| `StaticAttachment` | [`Jeopardy/Misc/static-handout`](../challenges/Jeopardy/Misc/static-handout/) |
| `StaticAttachment` with per-participation provenance | [`Jeopardy/Misc/deterministic-variant`](../challenges/Jeopardy/Misc/deterministic-variant/) |
| `DynamicAttachment` | [`Jeopardy/Misc/dynamic-handout`](../challenges/Jeopardy/Misc/dynamic-handout/) — schema only; current per-team assignment is incomplete |
| shared `StaticContainer` | [`Jeopardy/Web/static-flag-service`](../challenges/Jeopardy/Web/static-flag-service/) |
| per-team `DynamicContainer` | [`Jeopardy/Web/dynamic-flag-service`](../challenges/Jeopardy/Web/dynamic-flag-service/) |
| platform-hosted `AttackDefense` | [`AD/Pwn/attack-defense-service`](../challenges/AD/Pwn/attack-defense-service/) |
| self-hosted `AttackDefense` | [`AD/Web/self-hosted-service`](../challenges/AD/Web/self-hosted-service/) |
| marker `KingOfTheHill` | [`Koth/Pwn/king-of-the-hill`](../challenges/Koth/Pwn/king-of-the-hill/) |
| managed Leaderboard `KingOfTheHill` | [`Koth/Web/managed-leaderboard-hill`](../challenges/Koth/Web/managed-leaderboard-hill/) |

For deterministic variants and trusted solve receipts, continue with
[`provenance.md`](provenance.md). For custom functional checks, continue with
[`checkers.md`](checkers.md).
