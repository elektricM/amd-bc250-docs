# Local AI and LLMs on the BC-250

The BC-250 can run large language models (LLMs, the technology behind chatbots) locally. The 16 GB of fast shared memory is the reason people use it for this.

!!! note "Where the numbers come from"
    Speeds below are measured by one community project, [akandr/bc250](https://github.com/akandr/bc250) (its README, last updated 2026-09-13, read 2026-12-15). They are one person's setup, not a guarantee. Your speed depends on your kernel, Mesa version, GPU clock and memory settings.

## Use Vulkan, not ROCm

ROCm (AMD's compute stack) does not support the BC-250 GPU (gfx1013). Two primary sources:

- The Bazzite issue [#6343](https://github.com/ublue-os/bazzite/issues/6343) states "ROCm does not support gfx1013" and reports that running `clinfo` (which goes through ROCm) hard-froze the board until it was power cycled.
- The akandr README says AMD's ROCm libraries do not ship gfx1013 support and that Vulkan was the only GPU compute path it found usable.

So: use the Vulkan backend of llama.cpp, which runs on the Mesa RADV driver you already have for gaming (see [Mesa Installation](../linux/mesa.md)). Do not install ROCm or OpenCL packages, and do not run `clinfo`.

## Run llama.cpp with Vulkan

Everything below is typed in a terminal (the Konsole, GNOME Terminal or similar app; on a server over SSH you are already in one).

1. Install the build tools and Vulkan development packages. The exact package names depend on your distribution, so follow the "Vulkan" section of the official [llama.cpp build guide](https://github.com/ggml-org/llama.cpp/blob/master/docs/build.md) for your system.
2. Download and build llama.cpp (this takes several minutes):

    ```bash
    git clone https://github.com/ggml-org/llama.cpp
    cd llama.cpp
    cmake -B build -DGGML_VULKAN=ON
    cmake --build build --config Release
    ```

    These are the commands from the official build guide. If `cmake` is "command not found", install it with your package manager first.

3. Download a model in GGUF format (a single `.gguf` file) from [Hugging Face](https://huggingface.co/models?library=gguf). Pick a file that is smaller than your free memory (see below). `Q4_K_M` files are a common size and quality choice.
4. Chat with it, replacing the path with the file you downloaded:

    ```bash
    ./build/bin/llama-cli -m /path/to/model.gguf -ngl 99
    ```

    `-ngl 99` puts the whole model on the GPU.

## Memory: what fits

CPU and GPU share the same 16 GB, so a model must fit in the memory the GPU is allowed to use. See [VRAM Configuration](../bios/vram.md) for the split and the dynamic VRAM limit. The akandr README reports that its 14B-class models only ran after it raised two kernel memory limits (the GTT size and the TTM `pages_limit`, its sections 3.2 and 3.3); read those sections before attempting a model larger than about 8 GB.

## Expected speed

From the akandr README (section 4.1: llama.cpp b9265, Mesa RADV 25.3.4, Fedora 43, kernel 6.18.9, GPU capped at 1500 MHz, stock 24 compute units, 4K context, median of 3 runs). "Tok/s" is tokens generated per second; about 5 to 10 is readable chat speed.

| Model | Quant | Generation tok/s | Memory used at 4K |
|---|---|---|---|
| llama3.2 3B | Q4_K_M | 80.6 | 2.2 GiB |
| qwen3 8B | Q4_K_M | 31.6 | 5.1 GiB |
| qwen3 14B | Q4_K_M | 20.1 | 8.9 GiB |
| gpt-oss 20B (llama.cpp) | MXFP4 | 66.1 | not listed |
| qwen3.5 35B-A3B (llama.cpp) | IQ2_M | 59.5 | 12.3 GiB |

Mixture-of-experts models (names like "35B-A3B" or "20B") only use a few billion parameters per token, so they run much faster than their size suggests. The same README reports that the 35B-A3B model ran at 25.1 tok/s through Ollama versus 59.5 tok/s through llama.cpp directly. After the [40 CU unlock](40cu-unlock.md) it reports a median 1.32x generation speedup (11 models, same build).

## Optional: a tuned fork

[TechMakesArt/llama.cpp-bc250](https://github.com/TechMakesArt/llama.cpp-bc250) is a snapshot fork of llama.cpp with BC-250 tuning. Its README states it is not actively maintained, and reports for Qwen 3.5 9B Q4_K_M (Ubuntu 24.04, kernel 6.8.0, Mesa 26.0.3): 37.00 tok/s with stock llama.cpp and 54.99 tok/s with the fork. It builds the same way as above. Prefer upstream llama.cpp unless you want that fork.
