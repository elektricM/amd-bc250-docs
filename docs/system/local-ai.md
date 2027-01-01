# Local AI and LLMs on the BC-250

The BC-250 can run large language models (LLMs, the technology behind chatbots) locally. The 16 GB of fast shared memory is the reason people use it for this.

Speeds are in the [table below](#speed). They come from a few single boards, so yours can differ with the clock, the compute units, the driver and the program version.

## Use Vulkan first

The Vulkan backend of llama.cpp runs on the Mesa driver you already have for gaming (see [Mesa Installation](../linux/mesa.md)). It is the easy way, and often the fastest.

AMD's ROCm does not support this GPU (gfx1013) as shipped. Do not install the standard ROCm or OpenCL packages and do not run `clinfo`: it [froze a board](https://github.com/ublue-os/bazzite/issues/6343) until it was power cycled.

ROCm does work with patches: [akandr/bc250-rocm](https://github.com/akandr/bc250-rocm) runs llama.cpp and PyTorch on Fedora 44 with a patched kernel module, other firmware, its own rocBLAS build and thirteen llama.cpp patches. It is the way to PyTorch and CUDA code. For llama.cpp the same page measures Vulkan faster at writing and ROCm faster at reading long prompts. A GPU reset still takes the whole machine down.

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

CPU and GPU share the same 16 GB, so a model must fit in the memory the GPU is allowed to use. See [VRAM Configuration](../bios/vram.md) for the split and the dynamic VRAM limit. For models above about 8 GB, [akandr/bc250](https://github.com/akandr/bc250/blob/main/Readme.md) raises the GTT size and the TTM `pages_limit` first (its sections 3.2 and 3.3).

- **Largest files run on one board:** about 12.5 GB with llama.cpp (Ornith 1.5 35B-A3B, IQ2_M, up to 256K context) and 12.43 GiB with [PreonStar](https://github.com/Trecto34/PreonStar) (Qwen4 35B-A3B, BCQ-M).
- **Largest normal (dense) models:** 30B to 32B in 2 or 3 bit, at 21 to 24 tokens per second.
- **Mixture-of-experts models** (names like "35B-A3B") use only a few billion parameters per word, so they answer two to four times as fast as a dense model of about the same file size.
- A screen and a desktop take memory too. The boards behind most rows run without one.

## Speed

Tokens per second. A token is about three quarters of a word, and 5 to 10 per second is reading speed. Under the prompt length are longer prompts as "prompt / answer".

<!-- measured:ai -->

What made a difference on the same board ([akandr/bc250](https://github.com/akandr/bc250/blob/main/Readme.md), December 2026):

- 24 to 40 compute units at 2000 MHz: answers 1.23 times as fast, prompts 1.34 times (middle of 11 models). At 1500 MHz it was 1.32 and 1.50 times in June.
- 1500 to 2000 MHz with 40 compute units: 1.11 and 1.25 times (33 runs).
- Ollama 0.20.0 to 0.40.26: 1.04 and 1.40 times (23 models). Some mixture-of-experts models answer two to three times as fast.

Each pair is on [Benchmarks & Power Draw](benchmarks.md#24-to-40-compute-units).

## Pictures and video

<!-- measured:pictures -->

Nobody has published speech recognition times. akandr/bc250 runs whisper.cpp with Vulkan and the model large-v3-turbo in 2.0 GB.
