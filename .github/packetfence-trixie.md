# Build PacketFence packages for Debian 13

The **PacketFence Trixie packages** workflow builds `proxysql` and `proxysql-pxc-scheduler` for Debian 13 (`amd64`) and tests that both packages install.

1. In the ProxySQL fork, open **Actions → PacketFence Trixie packages → Run workflow**.
2. Select `feature/packetfence-trixie-3.0.13` to build that branch. Selecting the default branch builds the current tip of the Trixie branch.
3. Leave **publish** unchecked for a test build. To publish a verified build, enable **publish** and set **packetfence_release** to the target release in `X.Y` format, such as `16.0`. Publication requires access to the target package repository.
4. Open the run to see the selected source commit and live build output. Download **proxysql-trixie-amd64** for the two `.deb` files or **proxysql-trixie-build-log** for the full build log. When publication is enabled, check the **publish** job for its result.

To start a test build with GitHub CLI, run this from a checkout of the ProxySQL fork.

```sh
gh workflow run packetfence-trixie.yml \
  --ref feature/packetfence-trixie-3.0.13 \
  -f publish=false
```
