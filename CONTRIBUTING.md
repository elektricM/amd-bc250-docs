# Contributing to BC250 Documentation

Solutions posted only in Discord get lost. Adding them here makes them searchable, versioned, and easier for the next person hitting the same problem to find.

## Quick Start (No Git Knowledge Required)

### Method 1: Edit Directly on GitHub (Easiest)

1. **Browse to the page you want to edit** on GitHub: https://github.com/elektricM/amd-bc250-docs/tree/main/docs
2. **Click the pencil icon** (✏️) in the top right
3. **Make your changes** using the editor
4. **Scroll down** and click "Propose changes"
5. **Click "Create pull request"**

Done! We'll review and merge your contribution.

### Method 2: Report Issues

Found incorrect information or missing content?

1. Go to https://github.com/elektricM/amd-bc250-docs/issues
2. Click "New Issue"
3. Describe what's wrong or what's missing
4. Submit

We'll fix it or add the missing information.

## What's Most Useful

Anything that helps the next person fix a problem faster:

- Tested hardware (power supplies, cooling, displays, adapters)
- Game compatibility (FPS, settings, issues, workarounds)
- Troubleshooting solutions you've actually used
- Distribution-specific setup steps
- BIOS settings for specific use cases
- Benchmark results with your configuration
- Typo fixes, clearer explanations, missing commands
- Screenshots, diagrams, dmesg or sensor captures

### Please don't

- Add unverified claims or speculation. If you didn't test it, say "reportedly" and cite the source.
- Copy proprietary BIOS files or copyrighted content.
- Mix unrelated changes in one PR.

## Add a case to the catalogue

The [cases catalogue](https://elektricm.github.io/amd-bc250-docs/community/cases/) is built from `docs/community/cases-data.json` by `hooks/cases.py`. There are two ways to add a design.

**Path 1: issue form (no Git needed).** Open a [new issue](https://github.com/elektricM/amd-bc250-docs/issues/new/choose) and pick "Add a case". Fill in what the listing says: name, link, author, PSU, cooler, fans, size, printer bed, free or paid, a photo URL and whether you tested it on a BC-250. A maintainer adds the entry.

**Path 2: pull request.** Append an object to the array in `docs/community/cases-data.json`. The file is checked against `docs/community/cases-schema.json` in CI, and ids must be unique. Fields:

| Field | Type | Notes |
|---|---|---|
| `id` | string | Unique, lowercase, hyphenated (for example `author-case-name`) |
| `name` | string | Design name |
| `author` | string or null | Designer, if known |
| `psu_family` | string | `flexatx`, `atx`, `sfx`, `lop`, `lrs`, `server-1f`, `hp-server`, `ps3`, `tfx`, `led-driver`, `external` (external PSU or the PSU of a PC case) or `other` |
| `psu_label` | string | Human readable PSU, or an empty string if unknown |
| `availability` | string | `public`, `discord`, `wip`, `commercial`, `unpublished`, `request` or `unknown` |
| `section` | string | PSU type in words |
| `description` | string | What it is and anything you verified, in your own words. Do not guess |
| `links` | object | Any of `printables`, `makerworld`, `thingiverse`, `cults3d`, `reddit`, `discord`, `github`, `ebay`, `etsy`, `gdrive` |
| `printables_id`, `makerworld_id` | string or null | Numeric id from the model URL, as a string |
| `thumbnail` | string or null | Image URL on the listing's own site. The script below copies it |
| `is_remix` | boolean | Whether it is a remix of another design |

These fields are optional. Leave one out when the listing does not say: the page shows it as not stated, and a filter lists the case under "not stated". The full list with all other fields is in `cases-schema.json`.

| Field | Type | Notes |
|---|---|---|
| `psu_also` | list | Other PSU families the same design takes, with the same values as `psu_family` |
| `kind` | string | `open-frame`, `mount` or `part`. Leave out for a full case |
| `cooling` | list | `stock` (stock heatsink), `cpu-cooler` or `liquid` |
| `fans` | string | For example `2× 120 mm + 1× 92 mm` |
| `bed_mm` | number | Smallest printer bed the listing names, in mm |
| `size_mm`, `volume_l` | list, number | Outside size in mm, and the volume in litres if the listing states it. The page works the volume out from the size |
| `psu_models`, `coolers` | list | Models the listing names |
| `pictures` | list | Up to three more image URLs |
| `copy_pictures` | boolean | `false` when the maker forbids copies. The page then shows a neutral box |
| `published`, `licence` | string | Filled in by the script below: the first publish date on Printables or MakerWorld, and the licence there or on GitHub |
| `stats` | object | Downloads, likes, makes or stars per site, with the date they were read. Never type these by hand |

The page sorts by `stats`. To refresh the numbers of all cases, run this from the root of the repo:

```bash
python3 .github/update_case_stats.py
```

The page shows copies of the pictures, with the maker and the listing as credit. To copy the pictures of new entries (needs `pip install pillow`):

```bash
python3 .github/fetch_case_pictures.py
```

Without it the case shows a neutral box instead of its picture. Only add designs you have seen yourself. Mark anything unverified as such in the description.

## Add a row to a data table

Each table is one file in `docs/data/`. A row is one entry in it, and the page is built from the file.

| File | Page |
|---|---|
| `power-supplies.json` | [Power Supply Data](https://elektricm.github.io/amd-bc250-docs/hardware/power-supplies/) |
| `cooling.json` | [Cooler Data](https://elektricm.github.io/amd-bc250-docs/hardware/cooler-data/) |
| `accessories.json` | [Accessories](https://elektricm.github.io/amd-bc250-docs/hardware/accessories/) |
| `prices.json` | [Buying a Board](https://elektricm.github.io/amd-bc250-docs/hardware/buying/) |
| `bios.json` | [BIOS Versions](https://elektricm.github.io/amd-bc250-docs/bios/versions/) |
| `faults.json` | [Faults and Repairs](https://elektricm.github.io/amd-bc250-docs/troubleshooting/repairs/) |

- Copy a similar entry and change it. The allowed fields are in the `-schema.json` file next to it.
- Every entry needs a source with its `date`, or with `read` (the day you read it) when the page has no date.
- Leave out what the source does not say. Do not guess and do not work out averages.
- Temperatures need the load, and the clocks if you know them.
- One person's experience is "one report". Do not name private persons.

Check your change from the root of the repo:

```bash
pip install -r requirements.txt
python3 .github/validate_data.py
mkdocs build --strict
```

## Add a measurement

Frame rates, benchmark scores, AI speeds, emulation and power draw are data, not text. The tables on the site are built from the files in `docs/measurements`. To add a result, append one object to the right file:

| File | What | Shown on |
|---|---|---|
| `games.json` | A game: frame rate, or whether it runs | Frame Rates, Game Compatibility |
| `benchmarks.json` | A benchmark score | Benchmarks & Power Draw |
| `comparisons.json` | Two runs where only one thing changed | Benchmarks & Power Draw |
| `ai.json` | A language, picture or video model | Local AI |
| `emulation.json` | A console game in an emulator | Emulation |
| `power.json` | Power draw | Benchmarks & Power Draw |

```json
{
  "game": "Cyberpunk 2077",
  "status": "works",
  "resolution": "1080p",
  "preset": "High",
  "upscaler": "none",
  "fps": 53.9,
  "low_1": 40.3,
  "compute_units": 36,
  "gpu_mhz": 2000,
  "cpu_mhz": 3850,
  "source": "https://www.youtube.com/watch?v=HbW4EX4ujuk",
  "date": "2026-06-25",
  "kind": "measured"
}
```

- All fields are in [`docs/measurements/schema.json`](docs/measurements/schema.json). Leave a field out when you do not know it. Do not guess, and do not average different runs.
- `source` links to the place where the number can be seen, `date` is the day or month of the test.
- `kind`: `measured` (the source shows its own test), `report` (one owner's word) or `secondhand` (the source repeats somebody else).
- No names of private persons.

Check it with `python3 .github/validate_measurements.py` (needs `pip install -r requirements.txt`). CI runs the same check.

## Documentation Structure

```
docs/
├── getting-started/     # First-time setup
├── hardware/           # Specs, power, cooling, displays
├── bios/              # BIOS flashing, VRAM, overclocking
├── linux/             # Distribution setup guides
├── drivers/           # RADV, environment variables
├── system/            # Governor, sensors, power management
├── gaming/            # Games, frame rates, emulation
├── measurements/      # Measurements behind the tables
├── troubleshooting/   # Common problems and solutions
└── reference/         # Quick references
```

## For Advanced Contributors (Using Git)

### Setup Local Environment

```bash
# Clone the repository
git clone https://github.com/elektricM/amd-bc250-docs.git
cd amd-bc250-docs

# Install dependencies
pip install mkdocs-material

# Preview your changes locally
mkdocs serve
# Open http://127.0.0.1:8000/ in your browser
```

### Making Changes

```bash
# Create a new branch
git checkout -b fix-something

# Edit files in docs/ directory
# Preview changes with: mkdocs serve

# Stage your changes
git add docs/

# Commit with a clear message (see Pull Request Guidelines below for the prefix)
git commit -m "fix: correct Fedora setup instructions for Mesa 25.1"

# Push to your fork
git push origin fix-something

# Create pull request on GitHub
```

## Pull Request Guidelines

A few conventions that keep the docs reviewable and the commit history readable.

### Commit messages

Short single-line subject prefixed by type, blank line, then a body explaining what changed and why.

Allowed prefixes, lowercase, no subscope:

- `docs:` documentation add or edit
- `fix:` correcting an error or outdated information
- `feat:` new site feature (theme override, plugin, nav change)
- `chore:` refactor, dependency bumps, non-functional mkdocs.yml cleanup

Examples:

- `docs: add Alpine Linux setup guide`
- `fix: correct VRAM pages_limit value in Fedora CoreOS guide`
- `chore: bump mkdocs-material to 9.5`

### One change per PR

Keep each PR focused on one logical change. Typo fix and new distro guide should be two PRs. Mixed PRs are slower to review and harder to revert.

### Hardware-verified claims

If you add a command, parameter, kernel option, or BIOS setting, run it on a BC-250 first and confirm the outcome. Real output (sensors, dmesg, benchmark scores) is better than paraphrase.

### Cite the source

For non-obvious claims (performance numbers, kernel-version requirements, "stable up to X MHz"), say where the information came from: your own bench, a Discord thread, an upstream kernel commit. "Reportedly" is fine for unconfirmed claims as long as it's flagged.

### Cross-reference, don't duplicate

If a step is already documented elsewhere (governor setup, BIOS flashing, kernel choice), link to that page instead of copying the steps. Keeps the site maintainable.

### PR title matches the commit subject

Use the same line for the PR title and the commit subject. If the PR has multiple commits and we squash-merge, that subject becomes the merged commit.

### Writing Guidelines

**Style:**
- Use clear, concise language
- Write for beginners but include advanced details
- Use code blocks for commands
- Add warnings for risky operations

**Markdown Format:**
```markdown
# Page Title

Brief introduction explaining what this page covers.

## Section Heading

Content here.

### Subsection

More specific content.

!!!warning "Important Warning"
    Use admonitions for critical information.

!!!tip "Pro Tip"
    Helpful hints for users.

```bash
# Code blocks with syntax highlighting
sudo dnf install mesa-vulkan-drivers
```

**Links:**
```markdown
[From a page in docs/linux/ to docs/bios/flashing.md](../bios/flashing.md)
[External link](https://example.com/)
```
```

**Testing:**
- Test all commands you document
- Verify links work
- Check formatting with `mkdocs serve`

## Contribution Examples

### Example 1: Adding Game Compatibility

Edit `docs/gaming/compatibility.md`:

```markdown
### Cyberpunk 2077

**Status:** ✅ Playable
**Performance:** 45-60 FPS @ 1080p Medium
**VRAM:** 512MB dynamic or 8GB/8GB split
**Settings:**
- RT: Off (too demanding)
- FSR: Quality mode
- Launch options: `gamemoderun %command%`

**Issues:**
- Occasional stuttering in crowded areas
- Fixed with kernel 6.13+
```

### Example 2: Adding Troubleshooting Solution

Edit `docs/troubleshooting/boot.md`:

```markdown
### Black Screen After Kernel Update

**Symptoms:**
- System boots but no display output
- Fans running normally

**Solution:**
1. Boot into recovery kernel from GRUB
2. Downgrade to previous kernel version:
   ```bash
   sudo dnf downgrade kernel
   ```
3. Report kernel version that failed on GitHub Issues
```

### Example 3: Adding Distribution Guide

Create new file `docs/linux/gentoo.md`:

```markdown
# Gentoo Setup

Step-by-step guide for setting up BC250 on Gentoo.

## Prerequisites
- Gentoo installation media
- Basic Gentoo knowledge

## Installation
[...]
```

Then add to `mkdocs.yml`:
```yaml
- Linux Setup:
    - Gentoo Setup: linux/gentoo.md
```

## Review Process

1. Submit your PR
2. Automated checks verify the site builds
3. Maintainer review for accuracy and clarity
4. Feedback if changes are needed
5. Merge, automatic publish to https://elektricM.github.io/amd-bc250-docs/

## Questions?

- **Documentation issues:** Open an issue on GitHub
- **General BC250 discussion:** Join the [Discord](https://discord.gg/8eZfFWhczz) (but please document solutions here!)
- **Pull request help:** Ask in the PR comments

## License

By contributing, you agree your contributions will be licensed under CC BY-SA 4.0 for documentation and MIT for code examples.
