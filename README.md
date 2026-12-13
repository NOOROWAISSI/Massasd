# MASSAD AI Studio

A multilingual culinary assistant prototype for spice discovery, recipe guidance and personalized cooking.

## Features

- **AI Chef:** recipe guidance, ingredient alternatives and local AI assistance.
- **Flavor DNA:** taste preferences and personalized suggestions.
- **Spice Atlas:** spice profiles, dish compatibility and an integrated blend builder.
- **Live Voice Chef:** continuous turn-taking voice sessions with cooking context.
- English, Dutch and Arabic (RTL) support.

## Technology

HTML, CSS and JavaScript frontend; Python backend; Ollama with Gemma 3 4B; JSON culinary references and SQLite persistent cache. No paid AI API is required.

## Getting started (V52)

Install Python 3.10+ and Ollama, then install the default model:

```bash
ollama pull gemma3:4b
```

On Windows, run `START-MASAD.bat` and open http://127.0.0.1:8770/. Chrome or Edge is recommended for voice features. Browser speech recognition may require internet access and microphone permission.

## Reliability and testing

V52 uses local culinary retrieval, structured recipe validation and review, conservative shared caching, identical-request coalescing, bounded model concurrency and overload protection. Cache diagnostics: `/api/cache-status`.

Run the automated checks from the source directory:

```bash
python -m unittest discover -v
node test_atlas_v44.cjs
node test_atlas_v45.cjs
```

Model-dependent automated tests use simulated responses. Real-device speech, live inference performance and production-scale load still require testing. Culinary suggestions and illustrative spice profiles are not verified manufacturer formulations.

## Repository status

The complete V52 source is imported. The `release/v52` branch is the stabilization baseline. Local cache, credentials, personal data and model weights must not be committed.

This prototype is intended for local development; it is not a production hosting configuration. See [release verification](docs/release-verification.md) for acceptance tests and deployment gates.
