# Aroostook Imagination Machine

Touch-first AI creature-creation exhibit developed for the Children's Museum of Aroostook County.

This repository is designed so GitHub Actions builds the application into a Docker image in GitHub Container Registry (GHCR). The finished image can be deployed with Unraid's normal **Add Container** interface; Docker Compose is not required.

## Important security rule

Never put an OpenAI API key in this repository.

The API key is supplied to the container as an environment variable in Unraid.

## Automatic container build

Every push to the default branch builds:

    ghcr.io/YOUR-GITHUB-USERNAME/aroostook-imagination-machine:latest

The workflow is in:

    .github/workflows/docker-publish.yml

After the first successful workflow run, go to the package settings on GitHub and make the container package public if you want Unraid to pull it without registry credentials.

See `UNRAID.md` for the exact Add Container settings.

## Application modes

- `development` — no public access gate/rate limiting
- `private_demo` — access code + rate limits
- `public_demo` — access code + secure cookie + rate limits; intended behind HTTPS
- `kiosk` — dedicated museum kiosk without the public access-code gate

## AI providers

Current:
- OpenAI text
- OpenAI image generation
- OpenAI transcription
- Browser/local text-to-speech

The provider abstraction is intentionally designed for later Ollama / ComfyUI / Whisper adapters.
