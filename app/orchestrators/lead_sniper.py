"""
lead_sniper.py — Orchestrator for lead-hunting module.

This is the CLI (and API) entrypoint for your lead dorking/response bot.
- It will launch Chrome instances for each profile/port you specify.
- It will coordinate the scheduled lead search ("poller") logic.
- Todo: trigger by API, live monitoring, multi-account handling, etc.
"""
import os
import time
import argparse
from app.adapters.chrome import launch_chrome
from app.modules.lead_sniper import poller

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

def run(wait_login=False, cli_mode=True):
  """
  Entrypoint for the CLI (app/app.py will call this when you select 'lead-sniper').
  - Launches the needed Chrome instances (so profiles persist!)
  - Starts your lead-hunter logic (now: just runs once; later: add scheduler)
  """

  # --- Define which ports/profiles to use for Chrome debugging ---
  # You can adjust these as you add more profiles/accounts.
  ports = [9222, 9223]                  # Add more ports as needed
  profiles = ["sniper1", "sniper2"]     # These folders will persist logins/sessions

  # --- Launch Chrome instances ---
  for port, profile in zip(ports, profiles):
    launch_chrome(port=port, profile_name=profile)

  # Only pause if we are in CLI mode and --wait-login was set
  if wait_login and cli_mode:
    input("Chrome instances spun up. Please log in to all necessary accounts, then press enter to continue")

  print("Waiting 5 seconds for Chrome to initialise")
  time.sleep(5)

  # --- Run the actual lead-hunting logic (poller) ---
  # (You can add a loop, or a proper scheduler here later!)
  print("Starting lead dorker logic now.")

  poller.run_once(ports=ports, profiles=profiles)

  print("All done! (You can schedule this for repeated runs in the future.)")