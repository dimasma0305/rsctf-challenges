# ZIP patches for hosted A&D

Use the [hosted ZIP starter package](../.templates/challenges/AD/Pwn/hosted-zip).
See [Hosted + ZIP](ad-templates.md#hosted--zip) for building its original service image.
ZIP patching uses `type: AttackDefense` and `ad.selfHosted: false`.
BYOC teams apply patches on their own hosts.

## Configure ZIP patching

Import this hosted A&D challenge through a trusted **Repository Binding** before kickoff.

```yaml
ad:
  selfHosted: false
  zipPatch: true
  allowStarterDownload: false
```

- `zipPatch` lets teams preview, save, build, and deploy revisions from a ZIP.
- `allowStarterDownload` lets teams download the original source and SSH recovery ZIPs during the event. Set it to `true` to distribute that source through the Toolkit.

RSCTF packages the committed `src/` directory when either option is enabled. Put
the Dockerfile directly in `src/`. Keep organizer files outside that directory.

## Prepare the starter ZIP

1. Import the challenge and build its service image from the source you intend to
   give teams.
2. Archive the files from that same service build context. The ZIP needs a
   `Dockerfile` at its root, alongside the files it builds. Include only files you
   intend to distribute to teams.
3. In **Admin → Games → Challenges → Team patching**, choose **Starter ZIP for team
   patches**, upload the ZIP, and click **Save starter ZIP** before kickoff. Verify
   the starter is paired with the correct original image. Set the two access
   switches on the saved starter.

For example, from the repository root you can archive a reviewed, committed
`src/` directory directly. Set the path to your challenge and use the revision
from which its original image was built.

```sh
service=challenges/AD/Pwn/your-challenge/src
revision=HEAD
git archive --format=zip --output=starter.zip "$revision:$service"
```

## Optional ZIP metadata

| Template | When to use it |
| --- | --- |
| [`.rsctf-ssh.json.example`](../.templates/ad-patch/.rsctf-ssh.json.example) | Register source paths for hosted Docker SSH edit history. Copy it to the ZIP root as `.rsctf-ssh.json` and match each source path to the corresponding file in your service image. |
| [`.rsctf-data-dir.example`](../.templates/ad-patch/.rsctf-data-dir.example) | Use a persistent data directory for hosted Kubernetes. Copy it to the ZIP root as `.rsctf-data-dir`, put your service's data path on its single line, then save the starter before provisioning. |

## Rehearse the team flow

In a hidden event, sign in as a team member and open **A&D Toolkit → Patch your
service**. Edit the supplied starter, upload the revised ZIP, and use **Compare
files**. **Save private revision** records the source. Deployment is a
separate step that uses a built revision.

Use `rsctf challenge patch-preview starter.zip candidate.zip` to review paths and
permission changes locally. See the [RSCTF organizer guide](https://github.com/dimasma0305/rsctf/blob/4c877bdadb4b020702585c59038273a8eeb95ec4/docs/organizers/challenges.md#compare-two-ad-source-zips)
for builds, deployment, rollback, and storage.
