#!/usr/bin/env python3
"""
Simple example using unofficial Gemini API with cookie authentication.

This script demonstrates the basic pattern for using gemini_webapi:
1. Load cookies from environment variables
2. Initialize the client
3. Generate a single response
"""

import asyncio
import os
from dotenv import load_dotenv
from gemini_webapi import GeminiClient
import http.cookiejar

# Load environment variables from .env file
load_dotenv()

def load_cookies():
    """Load cookies from multiple sources in priority order."""
    cookies = {}

    # Try environment variables first
    env_psid = os.getenv("GEMINI_SECURE_1PSID")
    env_psidts = os.getenv("GEMINI_SECURE_1PSIDTS")
    if env_psid:
        cookies["__Secure_1PSID"] = env_psid
        if env_psidts:
            cookies["__Secure_1PSIDTS"] = env_psidts
        return cookies

    # Try cookie.txt file (Netscape format)
    if os.path.exists("cookie.txt"):
        try:
            cookie_jar = http.cookiejar.MozillaCookieJar()
            cookie_jar.load("cookie.txt")
            for cookie in cookie_jar:
                if cookie.name in ["__Secure_1PSID", "__Secure_1PSIDTS"]:
                    cookies[cookie.name] = cookie.value
            return cookies
        except:
            # Fall back to simple key=value format
            with open("cookie.txt") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        key, value = line.split("=", 1)
                        cookies[key.strip()] = value.strip()
            return cookies

    return cookies

async def main():
    """Main async function to demonstrate simple Gemini usage."""

    # Load cookies from various sources
    cookies = load_cookies()

    # Initialize client with cookies
    if not cookies:
        print("Error: No cookies found!")
        print("Set GEMINI_SECURE_1PSID in .env, or create cookie.txt")
        return

    client = GeminiClient(
        Secure_1PSID=cookies.get("__Secure_1PSID"),
        Secure_1PSIDTS=cookies.get("__Secure_1PSIDTS")
    )

    # Initialize the client (connects to Gemini web API)
    await client.init()

    # Generate content
    response = await client.generate_content("Hello! What's 2 + 2?")

    # Print the response
    print(f"Gemini says: {response.text}")

if __name__ == "__main__":
    asyncio.run(main())
