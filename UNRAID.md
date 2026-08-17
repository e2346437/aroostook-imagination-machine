# Unraid deployment

No Docker Compose is required.

## 1. Upload this repository to GitHub

Create a new GitHub repository, upload all of these files, and commit them to `main`.

Do **not** add your OpenAI API key to GitHub.

## 2. Let GitHub build the image

Open the repository's **Actions** tab.

The `Build and publish Docker image` workflow should run automatically. When it succeeds, the image is:

    ghcr.io/YOUR-GITHUB-USERNAME/aroostook-imagination-machine:latest

If the GHCR package is private, either make the package public in GitHub package settings or configure registry credentials in Unraid. For a simple demo image that contains no secrets, making the image package public is easiest.

The image itself contains no OpenAI API key.

## 3. Unraid -> Docker -> Add Container

Use these basic settings:

Name:
    imagination-machine

Repository:
    ghcr.io/YOUR-GITHUB-USERNAME/aroostook-imagination-machine:latest

Network Type:
    Bridge

Console shell command:
    Shell

WebUI:
    http://[IP]:[PORT:8765]/

Add a port mapping:

Container Port:
    8765
Host Port:
    8765
Protocol:
    TCP

Add a persistent path:

Container Path:
    /app/data
Host Path:
    /mnt/user/appdata/imagination-machine
Access Mode:
    Read/Write

## 4. Add environment variables in Unraid

For a protected board demo:

OPENAI_API_KEY
    your OpenAI API key

TEXT_PROVIDER
    openai

IMAGE_PROVIDER
    openai

TRANSCRIPTION_PROVIDER
    openai

OPENAI_TEXT_MODEL
    gpt-5-mini

OPENAI_IMAGE_MODEL
    gpt-image-2

OPENAI_TRANSCRIBE_MODEL
    gpt-transcribe

OPENAI_IMAGE_QUALITY
    low

MUSEUM_NAME
    Children's Museum of Aroostook County

SESSION_TIMEOUT_SECONDS
    90

APP_MODE
    public_demo

PUBLIC_DEMO_ENABLED
    true

DEMO_ACCESS_CODE
    choose a code for the board

DEMO_SECRET_KEY
    use a long random value

DEMO_COOKIE_HOURS
    12

RATE_LIMIT_SECONDS
    30

DAILY_GENERATION_LIMIT
    50

MAX_UPLOAD_MB
    10

PUBLIC_ADMIN_ENABLED
    false

TRUST_PROXY_HEADERS
    false

ADMIN_PIN
    choose a different private PIN

## 5. Generate DEMO_SECRET_KEY

From an Unraid terminal:

    python3 -c "import secrets; print(secrets.token_urlsafe(48))"

If Python 3 is unavailable on the host, any cryptographically random 48+ character secret is fine.

## 6. Local-only test

For the first test, use:

APP_MODE
    private_demo

This allows the signed login cookie over ordinary HTTP on your LAN.

Browse to:

    http://UNRAID-IP:8765

## 7. Public HTTPS demo

For an Internet-facing board demo, use:

APP_MODE
    public_demo

`public_demo` marks the access cookie Secure, so the public site must be HTTPS.

Put Nginx Proxy Manager, Caddy, Traefik, Cloudflare Tunnel, or another trusted HTTPS reverse proxy in front of the container.

When the reverse proxy is correctly configured to replace/sanitize client IP forwarding headers, change:

TRUST_PROXY_HEADERS
    true

Do not set this true while exposing port 8765 directly to arbitrary Internet clients.

## 8. Emergency spending stop

Change:

PUBLIC_DEMO_ENABLED
    false

Apply the container update.

This prevents public demo login/generation while leaving the container itself healthy.

## Recommended initial limits

For a board demo:

RATE_LIMIT_SECONDS
    30

DAILY_GENERATION_LIMIT
    25

OPENAI_IMAGE_QUALITY
    low

Once you know the actual cost per creature, increase the daily limit as desired.

## Updating after a new GitHub commit

GitHub Actions rebuilds the `latest` tag.

In Unraid:
1. Check for updates on the Docker page, or force-pull the image.
2. Apply the update/recreate the container.
3. All Unraid environment variables and `/app/data` remain outside the image.

## Optional manual build on Unraid

If you do not want to use GHCR, Unraid's terminal can build directly from a public GitHub repository:

    docker build -t aroostook-imagination-machine:latest https://github.com/YOUR-USER/YOUR-REPO.git

Then set the Add Container **Repository** field to:

    aroostook-imagination-machine:latest

GHCR is generally easier for upgrades because Unraid can pull new image versions normally.
