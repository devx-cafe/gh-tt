---
title: "semver"
description: "Read and create semantic version tags with gh tt semver."
---

`gh tt semver` reads and creates local Git tags. Use `--no-run` with `bump`
or `init` to preview a command without creating a tag. Tags are not pushed
automatically.

## Prefix namespaces

The configured `semver.prefix` in the repository's `.tt-config.json`
defaults to an empty string. Override it with `--prefix` on lookup, `list`,
`bump`, `init`, or `note`:

```sh
gh tt semver --prefix v
gh tt semver --prefix v --prerelease
gh tt semver list --prefix v
gh tt semver bump --prefix v --patch --prerelease --no-run
gh tt semver note --prefix v
```

Only tags beginning with the exact selected prefix, followed by a valid
semantic version, participate in that namespace. Other tags remain visible
under `list --all` or `list --other`. Use `--prefix ''` to explicitly select
unprefixed tags even when a prefix is configured.

## Releases and prereleases

For a repository whose highest version is `v0.1.0`, this previews
`v0.1.1-alpha.1`, without creating `v0.1.1`:

```sh
gh tt semver bump --prefix v --patch --prerelease --no-run
```

`--major` and `--minor` can also be combined with `--prerelease`. These
commands start a new prerelease from the highest existing stable or
prerelease version. When the namespace has no versions, the configured
`semver.initial` is the starting offset; its default is `0.0.0`.

Use `bump --prerelease` (or `--pre`) alone to advance an existing prerelease
that is newer than the latest stable version. It also works when there is no
stable version. If no eligible prerelease exists, specify a core bump to
start one. Use `bump --release` to promote an eligible prerelease to its
stable core version, for example `v0.2.0-alpha.2` to `v0.2.0`.

When an active older sequence uses a count without a dot, such as `alpha2`,
migrate it manually before bumping. SemVer sorts `alpha10` before `alpha9`,
and `alpha.3` before `alpha2`, so merely adding dotted tags alongside the
old sequence does not resolve the ambiguity. Coordinate any changes to
published tags with their consumers; `gh tt` never renames or deletes them.
Superseded legacy sequences do not block later bumps.

## Other commands

- `gh tt semver init --tag 0.1.0` initializes a namespace with a stable tag.
- `gh tt semver list` lists release, prerelease, and other tags. Use
  `--release`, `--prerelease`, or `--other` to filter, and `--sha` to show
  the commit SHA for semantic version tags.
- `gh tt semver bump --build` advances the build sequence on the highest
  version. `--no-sha` omits the commit SHA from the new build metadata.
  Build metadata does not change SemVer precedence.

## Release notes

Generate notes for a tag in a selected namespace:

```sh
gh tt semver note --prefix v --to "$RELEASE_TAG" --filename "$RELEASE_DIR/release-note.txt"
```

With an explicit SemVer `--to` tag and no `--from`, the starting point is the
highest plain release tag in the namespace that precedes the target. Plain
release tags have neither prerelease nor build metadata. For example, `v1.1.0`
and `v1.2.0-rc.1` use `v1.0.0` and `v1.1.0`, respectively. A build target
such as `v1.2.0+build.1` can use `v1.2.0` as its starting point. If no
eligible plain release exists, the command falls back to the root commit,
excluding that commit itself.

Use `--from` to specify a literal starting Git reference. With no `--to`, or
with a `--to` that is not a SemVer tag in the selected namespace, the existing
default selection applies.

Use `--help` on any command for the full syntax and `--verbose` for tracing.
