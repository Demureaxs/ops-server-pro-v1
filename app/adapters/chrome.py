"""
chrome.py — Adapter for launching Google Chrome with remote debugging and persistent profiles.

This module lets you programmatically spin up Chrome (or Chromium) instances with:
- A specified remote debugging port (for browser automation via CDP or Playwright)
- A persistent profile directory (so logins, cookies, session are kept)
- Cross-platform support (Windows, macOS, Linux)

Module designed for use with tools such as Scraping/Outreach/Lead-sniper
"""

import os
import sys
import pathlib
import platform
import subprocess

# Set absolute paths
HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

# Adds profile data to project root
PROFILES_DIR = os.path.join(PROJECT_ROOT, "profiles")


def find_chrome_path():
    """
    Attempts to find the Google Chrome (or Chromium) binary in a cross-platform way.
    Priority:
    1. CHROME_PATH env variable (explicit override)
    2. Typical install locations for Windows, macOS, Linux

    Returns:
      str — Path to the Chrome binary, or exits if not found.
    """

    # 1. Use the CHROME_PATH env var if available
    chrome_env = os.getenv("CHROME_PATH")
    if chrome_env and pathlib.Path(chrome_env).exists():
        return chrome_env

    # 2. OS-specific search
    system = platform.system().lower()
    if system == "windows":

        # Common Windows install paths for 64- and 32-bit
        candidates = [
            os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
            os.path.expandvars(
                r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"
            ),
        ]

        for path in candidates:
            if pathlib.Path(path).exists():
                return path

    elif system == "darwin":
        # Standard macOS install path
        mac_path = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

        if pathlib.Path(mac_path).exists():
            return mac_path

    else:
        # Most common Linux install paths (could be expanded as needed)
        for bin in [
            "/usr/bin/google-chrome",
            "/usr/bin/chromium-browser",
            "/snap/bin/chromium",
        ]:
            if pathlib.Path(bin).exists():
                return bin

    # If nothing found, fail loudly with advice
    print(
        "Chrome executable not found. Please set CHROME_PATH in your environment variables or install Chrome"
    )
    sys.exit(1)


def launch_chrome(
    port: int,
    profile_name: str,
    profiles_dir=PROFILES_DIR,
    headless=False,
    extra_args=None,
):
    """
    Launches a Chrome browser instance with remote debugging and persistent user profile.
    - Each Chrome instance is isolated by port and user profile dir.
    - Sessions, cookies, and logins persist across launches for each profile.

    Args:
      port: (int) Remote debugging port, e.g. 9222
      profile_name: (str) Name for the profile subdirectory (e.g. 'ig_marketing')
      profiles_dir: (str) Base folder for all Chrome profiles (relative or absolute path)
      headless: (bool) Run Chrome in headless mode (no UI, good for full automation)
      extra_args: (list[str]) Any extra CLI flags to pass to Chrome

    Returns:
      None (launches Chrome as a detached subprocess)
    """

    # Find the path to Chrome/Chromium
    chrome_path = find_chrome_path()

    # Make sure the user-data-dir exists for this profile
    user_data_dir = pathlib.Path(profiles_dir) / profile_name
    user_data_dir.mkdir(parents=True, exist_ok=True)

    # Prep Chrome cmd
    cmd = [
        chrome_path,
        f"--remote-debugging-port={port}",
        f"--user-data-dir={str(user_data_dir)}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-dev-shm-usage",
    ]

    if headless:
        cmd.append("--headless=new")  # New-style headless (Chrome 112+)

    if extra_args:
        cmd.extend(extra_args)  # Add any caller-supplied flags

    kwargs = {}

    # --- LAUNCH CHROME AS DETACHED PROCESS ---
    # This block ensures Chrome doesn't block your script and doesn't flood your console
    if platform.system().lower() == "windows":
        # Windows needs special flags to fully detach (and not pop a console)
        DETACHED_PROCESS = getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
        CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        kwargs["creationflags"] = DETACHED_PROCESS | CREATE_NO_WINDOW
        kwargs["stdout"] = subprocess.DEVNULL
        kwargs["stderr"] = subprocess.DEVNULL

    else:
        # POSIX: start_new_session detaches process group
        kwargs["start_new_session"] = True
        kwargs["stdout"] = subprocess.DEVNULL
        kwargs["stderr"] = subprocess.DEVNULL

    # Actually launch Chrome (non-blocking)
    subprocess.Popen(cmd, **kwargs)
    print(f"Launched Chrome on port {port} with profile '{profile_name}'")


# ---  EXAMPLE USAGE (Uncomment to test as a script) ---
# if __name__ == "__main__":

# launch_chrome(port=9222, profile_name='test_profile1')
# launch_chrome(port=9223, profile_name='test_profile2')
