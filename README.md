# Unofficial Gemini API Skill

A Claude Code skill for implementing code that uses Google's Gemini through unofficial, reverse-engineered means (`gemini_webapi` library).

## When This Skill Triggers

This skill activates when you mention Google's Gemini in combination with:
- **unofficial** API access
- **reverse-engineered** implementations
- **web-based** or **cookie-based** authentication
- **free access** methods (without official API keys)
- Any implementation using `__Secure-1PSID` cookies

## What This Skill Provides

The skill directs Claude to use the correct `gemini_webapi` library from [HanaokaYuzu/Gemini-API](https://github.com/HanaokaYuzu/Gemini-API) and provides:

1. **Authentication methods**: `.env` files, Netscape `cookie.txt`, browser auto-import
2. **15 usage patterns**: Single generation, streaming, conversations, image generation, etc.
3. **Complete examples**: Production-ready code with error handling
4. **Docker support**: Cookie persistence for containerized deployments

## Installation

### Option 1: Claude Code (Recommended)

Copy this skill directory to your skills folder:
```bash
cp -r unofficial-gemini-api ~/.claude/skills/
```

Restart Claude Code or reload skills.

### Option 2: Claude.ai

Package as `.skill` file using the skill-creator scripts, then upload via Settings → Skills → Add Skill.

## Quick Example

```python
from gemini_webapi import GeminiClient
import asyncio

async def main():
    client = GeminiClient(secure_1psid, secure_1psidts)
    await client.init()

    response = await client.generate_content("Hello, Gemini!")
    print(response.text)

asyncio.run(main())
```

## Authentication Setup

### Method 1: Environment Variables (.env)

```bash
# .env
GEMINI_SECURE_1PSID=your_cookie_value_here
GEMINI_SECURE_1PSIDTS=your_cookie_value_here
```

```python
import os
from dotenv import load_dotenv
from gemini_webapi import GeminiClient

load_dotenv()
client = GeminiClient(
    secure_1psid=os.getenv("GEMINI_SECURE_1PSID"),
    secure_1psidts=os.getenv("GEMINI_SECURE_1PSIDTS")
)
```

### Method 2: Cookie File (Netscape format)

Export cookies from your browser using an extension like "Get cookies.txt LOCALLY" (choose Netscape export):

```
# Netscape HTTP Cookie File
.google.com	TRUE	/	TRUE	1809084518	__Secure-1PSID	your_value_here
.google.com	TRUE	/	TRUE	1809084518	__Secure-1PSIDTS	your_value_here
```

```python
def load_cookies_from_netscape(filepath="cookie.txt"):
    cookies = {}
    with open(filepath) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            parts = line.split('\t')
            if len(parts) >= 7:
                name, value = parts[5], parts[6]
                if name in ("__Secure-1PSID", "__Secure-1PSIDTS"):
                    cookies[name] = value
    return cookies

cookies = load_cookies_from_netscape()
client = GeminiClient(cookies.get("__Secure-1PSID"), cookies.get("__Secure-1PSIDTS"))
```

### Method 3: Browser Auto-Import (Simplest)

```bash
pip install -U gemini_webapi[browser]
```

```python
from gemini_webapi import GeminiClient

# Just login to https://gemini.google.com in your browser
client = GeminiClient()
await client.init()
```

### Getting Cookies Manually

1. Go to https://gemini.google.com and log in
2. Press F12 → Network tab → Refresh
3. Copy `__Secure-1PSID` and `__Secure-1PSIDTS` from Request Headers → Cookie

## Key Features

| Feature | Description |
|---------|-------------|
| Cookie Auth | Uses browser cookies instead of API keys |
| Auto-Refresh | `__Secure-1PSIDTS` automatically refreshed in background |
| Streaming | Real-time response via `generate_content_stream` / `send_message_stream` |
| Multiple Models | gemini-3.1-pro, gemini-3.0-flash, gemini-3.0-flash-thinking |
| Image Generation | Generate and edit images with natural language |
| Gems | Custom system prompts via Gemini Gems |
| Extensions | @gmail, @youtube, @docs integration |
| Async | Full async/await architecture |

## Available Models (gemini_webapi 1.21.0+)

| String | Enum | Description |
|--------|------|-------------|
| `unspecified` | `Model.UNSPECIFIED` | Default model |
| `gemini-3.1-pro` | `Model.G_3_1_PRO` | Most capable |
| `gemini-3.0-flash` | `Model.G_3_0_FLASH` | Faster, good for most tasks |
| `gemini-3.0-flash-thinking` | `Model.G_3_0_FLASH_THINKING` | Enhanced reasoning |

```python
from gemini_webapi.constants import Model

response = await client.generate_content(
    "Your prompt here",
    model=Model.G_3_0_FLASH  # or string: "gemini-3.0-flash"
)

# Also works with start_chat
chat = client.start_chat(model="gemini-3.1-pro")
```

## Common Use Cases

### 1. Simple Generation
```python
response = await client.generate_content("What's the capital of France?")
print(response.text)
```

### 2. Streaming
```python
# Single-turn
async for chunk in client.generate_content_stream("Tell me a long story"):
    print(chunk.text_delta, end="", flush=True)

# Multi-turn
chat = client.start_chat()
async for chunk in chat.send_message_stream("Continue..."):
    print(chunk.text_delta, end="", flush=True)
```

### 3. Multi-Turn Conversation
```python
chat = client.start_chat()
response1 = await chat.send_message("My name is Alice")
response2 = await chat.send_message("What's my name?")
print(response2.text)  # "Alice"
```

### 4. Image Generation
```python
response = await client.generate_content("Generate 3 pictures of cats")
for i, image in enumerate(response.images):
    await image.save(path="output/", filename=f"cat_{i}.png", verbose=True)
```

### 5. File Upload
```python
response = await client.generate_content(
    "What's in this image?",
    files=["screenshot.png"]
)
```

### 6. Using Gems (System Prompts)

> **Note:** `fetch_gems()` is currently broken in gemini_webapi 1.21.0 due to a Google API
> response format change. See [issue #279](https://github.com/HanaokaYuzu/Gemini-API/issues/279).

```python
await client.fetch_gems(include_hidden=False)
coding_gem = client.gems.filter(predefined=True).get(id="coding-partner")
response = await client.generate_content("Help me debug this code", gem=coding_gem)
```

## init() Parameters

```python
await client.init(
    timeout=30,          # connection timeout in seconds
    auto_close=True,     # close after inactivity (recommended for chatbots)
    close_delay=300,     # inactivity threshold in seconds
    auto_refresh=True,   # auto-refresh __Secure-1PSIDTS in background (default True)
)
```

## Docker Cookie Persistence

```yaml
# docker-compose.yml
services:
  gemini-bot:
    environment:
      - GEMINI_COOKIE_PATH=/tmp/gemini_webapi
    volumes:
      - ./gemini_cookies:/tmp/gemini_webapi
```

## Error Handling

```python
from gemini_webapi.exceptions import GeminiAPIError

try:
    await client.init(timeout=30)
    response = await client.generate_content("Hello")
    print(response.text)
except GeminiAPIError as e:
    print(f"Gemini API error: {e}")
except asyncio.TimeoutError:
    print("Connection timed out")
```

## Important Notes

1. **Python 3.10+ is required**
2. **Terms of Service**: This uses an unofficial, reverse-engineered API. Use at your own risk.
3. **Rate Limiting**: Be mindful of request limits to avoid being flagged.
4. **Region Availability**: Image generation varies by region/account.
5. **Extensions**: Must be activated on the Gemini website first.
6. **Cookie Refresh**: For best results, export cookies from a private/incognito browser session.

## Links

- [Library Repository](https://github.com/HanaokaYuzu/Gemini-API)
- [PyPI Package](https://pypi.org/project/gemini-webapi/)

## License

This skill is provided as-is. The underlying `gemini_webapi` library has its own license terms.
