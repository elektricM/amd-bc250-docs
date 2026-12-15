# How to Contribute

Solutions posted only in Discord get lost. Adding them here makes them searchable, versioned, and easier for the next person hitting the same problem to find.

The full guide (local setup, commit rules, writing style, examples) is in [CONTRIBUTING.md on GitHub](https://github.com/elektricM/amd-bc250-docs/blob/main/CONTRIBUTING.md). This page covers the quick routes.

## Easy ways to contribute

### 1. Edit on GitHub (no Git knowledge needed)

Click the pencil icon at the top right of any page on this site. GitHub forks the repository for you and opens a pull request when you save.

### 2. Report a problem

Found incorrect or missing information? Use the [issue forms](https://github.com/elektricM/amd-bc250-docs/issues/new/choose):

- **Docs error:** wrong or outdated information, with the page and a source.
- **Tested config:** your board, BIOS, OS, kernel, Mesa and what worked.
- **Add a case:** a new design for the [cases catalogue](community/cases.md).

### 3. Share what you tested

Working PSU, cooler, display adapter, distro steps, kernel and BIOS settings, game results: put them on the relevant page, or post them with the tested config form and a maintainer will add them.

### 4. Suggest a community tool

Know a BC-250 project missing from [Community tools and projects](community/tools.md)? Open an issue with the repository link and what it does.

## What's most useful

- Hardware-verified results with exact versions (BIOS, kernel, Mesa)
- Fixes for problems you hit and solved
- Corrections to outdated steps
- Sources for claims, including Discord threads or upstream commits

Please do not add unverified claims (say "reportedly" and cite the source), copy proprietary BIOS files or copyrighted content, or mix unrelated changes in one PR.

## Commit and PR rules

Commit subjects use `docs:`, `fix:`, `feat:` or `chore:`, lowercase, with no scope. The PR title matches the commit subject. Details are in [CONTRIBUTING.md](https://github.com/elektricM/amd-bc250-docs/blob/main/CONTRIBUTING.md#commit-messages).

## Review process

1. Submit your pull request.
2. Automated checks verify the site builds.
3. A maintainer reviews it for accuracy and clarity.
4. After merge, the site publishes automatically.

## Questions?

- **How do I...?** Read [CONTRIBUTING.md](https://github.com/elektricM/amd-bc250-docs/blob/main/CONTRIBUTING.md)
- **Found a bug?** [Open an issue](https://github.com/elektricM/amd-bc250-docs/issues/new/choose)
- **Need help?** Ask in the [Discord](https://discord.gg/8eZfFWhczz), but add the answer here when solved.
