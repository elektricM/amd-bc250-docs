# AMD BC250 Documentation

[![Documentation](https://img.shields.io/badge/docs-live-blue.svg)](https://elektricM.github.io/amd-bc250-docs/)
[![License: CC BY-SA 4.0](https://img.shields.io/badge/License-CC%20BY--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-sa/4.0/)
[![Code License: MIT](https://img.shields.io/badge/Code%20License-MIT-yellow.svg)](LICENSE)
[![Contributions Welcome](https://img.shields.io/badge/contributions-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![Discord](https://img.shields.io/discord/1320414880956571719?color=7289da&label=Discord&logo=discord)](https://discord.gg/8eZfFWhczz)

**Run the AMD BC-250 (a cut-down PS5 APU on an ex-mining board) as a Linux gaming PC or desktop. Step by step guides for BIOS flashing, Fedora, Bazzite, CachyOS and more, plus drivers, cooling, troubleshooting and game compatibility.**

Created and maintained by [elektricM](https://github.com/elektricM), with the help of [these contributors](https://github.com/elektricM/amd-bc250-docs/graphs/contributors).

- **Read the docs:** [elektricM.github.io/amd-bc250-docs](https://elektricM.github.io/amd-bc250-docs/)
- **New to the BC-250?** [Start here](https://elektricM.github.io/amd-bc250-docs/getting-started/start-here/) for a shopping checklist and the path from BIOS flash to gaming.
- **Questions?** [FAQ](https://elektricM.github.io/amd-bc250-docs/reference/faq/) and [Glossary](https://elektricM.github.io/amd-bc250-docs/reference/glossary/)
- **Star this repo** if it saved you time. It helps other BC-250 owners find these docs.
- **Contribute:** found a solution? Add it so everyone can find it. See [CONTRIBUTING.md](CONTRIBUTING.md)

[![Preview](https://elektricM.github.io/amd-bc250-docs/assets/preview.png)](https://elektricM.github.io/amd-bc250-docs/)

## What's Included

- **Linux setup guides** for 7+ distributions (Fedora, Bazzite, CachyOS, Arch, Debian, Alpine, etc.)
- **BIOS flashing** and configuration (including GPU frequency patch)
- **Hardware specs** - power requirements, cooling, display compatibility
- **Hardware data** - [power supplies](https://elektricM.github.io/amd-bc250-docs/hardware/power-supplies/), [coolers](https://elektricM.github.io/amd-bc250-docs/hardware/cooler-data/), [accessories](https://elektricM.github.io/amd-bc250-docs/hardware/accessories/), [board prices](https://elektricM.github.io/amd-bc250-docs/hardware/buying/), [BIOS versions](https://elektricM.github.io/amd-bc250-docs/bios/versions/), [faults and repairs](https://elektricM.github.io/amd-bc250-docs/troubleshooting/repairs/)
- **Troubleshooting** - boot issues, performance problems, stability fixes
- **Gaming** - [which games run](https://elektricM.github.io/amd-bc250-docs/gaming/compatibility/), [frame rates](https://elektricM.github.io/amd-bc250-docs/gaming/frame-rates/), [emulation](https://elektricM.github.io/amd-bc250-docs/gaming/emulation/)
- **Measurements** - [benchmarks and power draw](https://elektricM.github.io/amd-bc250-docs/system/benchmarks/), [local AI speeds](https://elektricM.github.io/amd-bc250-docs/system/local-ai/)
- **Driver setup** - RADV configuration, environment variables
- **Community cases catalogue** - [321 designs](https://elektricM.github.io/amd-bc250-docs/community/cases/) with pictures, search and filters
- **System configuration** - GPU governor (cyan-skillfish-governor-smu recommended), sensors, power management

## Building Locally

```bash
# Install dependencies
pip install mkdocs-material

# Serve locally with live reload
mkdocs serve

# Build static site
mkdocs build
```

The site will be available at http://127.0.0.1:8000/

## Content Sources

Built from:
- BC250 Discord community (9,716 technical messages from 3,500+ members)
- [BC250 GitHub repository](https://github.com/mothenjoyer69/bc250-documentation)
- Last Updated: March 2026

## Contributing

**Please contribute your knowledge!** Instead of posting solutions in Discord where they get lost, add them to the documentation:

- **Easy way:** Click "Edit on GitHub" on any page and submit changes
- **Report issues:** Found wrong info? [Open an issue](https://github.com/elektricM/amd-bc250-docs/issues)
- **Full guide:** See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed instructions

**What we need:**
- ✅ Tested hardware configurations
- ✅ Game compatibility reports
- ✅ Troubleshooting solutions you've found
- ✅ Distribution-specific setup steps
- ✅ Fixes for outdated information

**Join Discord:** [https://discord.gg/8eZfFWhczz](https://discord.gg/8eZfFWhczz) - but please document your solutions here!

## License

- Documentation: CC BY-SA 4.0
- Code: MIT

Credit for reuse:

> [AMD BC250 Documentation](https://github.com/elektricM/amd-bc250-docs) by elektricM and contributors, CC BY-SA 4.0

---

Built with [MkDocs](https://www.mkdocs.org/) and [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/)
