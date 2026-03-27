# Setup Guide: Unofficial Gemini API Skill

This guide walks you through installing and using the unofficial-gemini-api skill.

## Prerequisites

- Claude Code or Claude.ai
- Python 3.10+ (for running generated code)
- Google account (for Gemini access)

## Installation

### For Claude Code (Recommended)

#### Step 1: Copy Skill to Skills Directory

```bash
# From anywhere, run:
cp -r /path/to/unofficial-gemini-api ~/.claude/skills/
```

Or if you cloned this repository:

```bash
# Assuming you're in the repository root
cp -r skills/unofficial-gemini-api ~/.claude/skills/
```

#### Step 2: Verify Installation

The skill should appear in Claude's available skills. You can verify by:

1. Opening Claude Code
2. Asking: "What skills do I have access to?"
3. You should see `unofficial-gemini-api` listed

#### Step 3: Test the Skill

Ask Claude:
```
I want to use Google's unofficial Gemini API with cookies.
```

The skill should trigger and provide implementation using `gemini_webapi`.

### For Claude.ai

#### Step 1: Package the Skill

```bash
cd /path/to/unofficial-gemini-api
python -m scripts.package_skill .
```

This creates `unofficial-gemini-api.skill` file.

#### Step 2: Upload to Claude.ai

1. Go to https://claude.ai
2. Click Settings → Skills
3. Click "Add Skill"
4. Select `unofficial-gemini-api.skill`
5. Click "Upload"

## First Use

### 1. Install the Library

```bash
pip install -U gemini_webapi
# Or for browser auto-cookie support:
pip install -U gemini_webapi[browser]
```

### 2. Get Your Cookies

#### Method A: Browser Auto-Import (Easiest)

If you installed with `[browser]`:

1. Log in to https://gemini.google.com in your browser
2. Done! The library will auto-import cookies

#### Method B: Manual Extraction

1. Log in to https://gemini.google.com
2. Press F12 to open DevTools
3. Go to **Network** tab
4. Refresh the page
5. Click any request
6. Look in **Request Headers** → **Cookie**
7. Copy values for:
   - `__Secure-1PSID`
   - `__Secure-1PSIDTS` (if available)

#### Method C: Export from Browser Extension

Use a browser extension like **"Get cookies.txt LOCALLY"** or **"Cookie-Editor"** to export cookies in Netscape format:

1. Install the extension
2. Visit https://gemini.google.com while logged in
3. Open the extension and choose **Netscape** export format
4. Save as `cookie.txt`

The file will look like:
```
# Netscape HTTP Cookie File
.google.com	TRUE	/	TRUE	1809084518	__Secure-1PSID	your_value_here
.google.com	TRUE	/	TRUE	1809084518	__Secure-1PSIDTS	your_value_here
```

### 3. Create Your First Script

Create `test_gemini.py`:

```python
from gemini_webapi import GeminiClient
import asyncio

async def main():
    # Option 1: Environment variables
    import os
    from dotenv import load_dotenv
    load_dotenv()
    client = GeminiClient(
        secure_1psid=os.getenv("GEMINI_SECURE_1PSID"),
        secure_1psidts=os.getenv("GEMINI_SECURE_1PSIDTS")
    )

    # Option 2: Manual cookies
    # client = GeminiClient("your_1psid_value", "your_1psidts_value")

    # Option 3: Browser auto-import
    # client = GeminiClient()

    await client.init()
    response = await client.generate_content("Hello, world!")
    print(response.text)

asyncio.run(main())
```

### 4. Run Your Script

```bash
python test_gemini.py
```

You should see Gemini's response.

## Usage Examples

### Ask the Skill for Help

Claude understands these prompts when the skill is active:

| Prompt | What You Get |
|--------|-------------|
| "Create a chatbot using unofficial Gemini API" | Complete chatbot implementation |
| "How do I stream Gemini responses with cookies?" | Streaming example with auth |
| "Implement image generation with gemini_webapi" | Image generation code |
| "Use Gmail extension with unofficial Gemini" | Extension integration example |
| "Create a Docker container for Gemini web API" | Docker setup with cookie persistence |

### Ask for Specific Features

```text
"Write a Python script that uses the unofficial Gemini API to:
1. Generate a long-form response with streaming
2. Save images to a local directory
3. Use a custom system prompt (gem)
4. Handle errors gracefully
```

The skill will provide complete, working code.

## Troubleshooting

### Skill Not Triggering

**Problem**: Skill doesn't activate when you mention unofficial Gemini.

**Solutions**:
1. Verify skill is installed: Check `~/.claude/skills/` directory
2. Restart Claude Code to reload skills
3. Try more explicit phrasing: "Use the unofficial Gemini API with cookie authentication"

### Import Error

**Problem**: `ModuleNotFoundError: No module named 'gemini_webapi'`

**Solution**:
```bash
pip install -U gemini_webapi
```

### Authentication Failed

**Problem**: Authentication errors when running code.

**Solutions**:
1. Verify cookies are current (cookies expire)
2. Check you're logged in to https://gemini.google.com
3. Try browser auto-import method
4. Check for typos in cookie values

### Cookie Refresh Issues

**Problem**: Cookies expire after some time.

**Solution**: The library auto-refreshes, but ensure:
- Process stays running (for long-running bots)
- Use `GEMINI_COOKIE_PATH` environment variable for persistence
- For Docker: Use volume mount as shown in README

## Advanced Setup

### Docker Deployment

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  gemini-bot:
    build: .
    environment:
      - GEMINI_SECURE_1PSID=${GEMINI_SECURE_1PSID}
      - GEMINI_SECURE_1PSIDTS=${GEMINI_SECURE_1PSIDTS}
      - GEMINI_COOKIE_PATH=/tmp/gemini_webapi
    volumes:
      - gemini_cookies:/tmp/gemini_webapi
    restart: unless-stopped

volumes:
  gemini_cookies:
```

Create `Dockerfile`:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Run the bot
CMD ["python", "bot.py"]
```

Create `.env`:

```bash
GEMINI_SECURE_1PSID=your_cookie_here
GEMINI_SECURE_1PSIDTS=your_cookie_here
```

Run:

```bash
docker-compose up -d
```

### Multiple Environments

For development vs production:

```bash
# .env.development
GEMINI_SECURE_1PSID=dev_cookie
GEMINI_SECURE_1PSIDTS=dev_cookie
```

```bash
# .env.production
GEMINI_SECURE_1PSID=prod_cookie
GEMINI_SECURE_1PSIDTS=prod_cookie
```

Load appropriate env:

```python
import os
from dotenv import load_dotenv

env = os.getenv("ENV", "development")
load_dotenv(f".env.{env}")
```

## Updating the Skill

When a new version is available:

```bash
# Backup current version
cp -r ~/.claude/skills/unofficial-gemini-api ~/.claude/skills/unofficial-gemini-api.backup

# Copy new version
cp -r /path/to/new/unofficial-gemini-api ~/.claude/skills/

# Reload Claude Code
```

## Uninstalling

To remove the skill:

```bash
rm -rf ~/.claude/skills/unofficial-gemini-api
```

## Getting Help

If you encounter issues:

1. Check the main [README.md](README.md) for detailed documentation
2. Visit the [gemini_webapi repository](https://github.com/HanaokaYuzu/Gemini-API)
3. Review the [examples](https://github.com/HanaokaYuzu/Gemini-API#usage) in the library

## Security Notes

- **Never commit** cookies to version control
- Add `*.env`, `cookies.txt` to `.gitignore`
- Use environment variables for production
- Rotate cookies periodically
- Consider rate limiting for production use

## Next Steps

Once setup is complete:

1. Explore the 15 usage patterns in the skill
2. Ask Claude for specific implementations
3. Review the comprehensive examples generated by the skill
4. Test with your own use cases

Happy coding with unofficial Gemini!
