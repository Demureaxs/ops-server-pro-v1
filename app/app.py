import os
import sys
import asyncio
import argparse
import importlib

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(HERE, ".."))

# ---- FEATURE REGISTRY ----
# This maps feature CLI names to module files in orchestrators/.
# If you add a new tool, just update this dict.
FEATURES = {
    "lead-sniper": "lead_sniper",  # "feature-name": "python_module_name"
    "scraper": "scraper",
    # Add more as needed ("scraper": "scraper")
}


# ---- INTERACTIVE MENU (if no -f/--feature flag is passed) ----
def select_feature():
    print("Select a feature to run: ")

    for index, key in enumerate(FEATURES.keys(), 1):
        print(f"{index}) {key}")

    while True:
        user_input = input("> ").strip()

        try:
            idx = int(user_input)
            feature = list(FEATURES.keys())[idx - 1]
            return feature

        except (ValueError, IndexError):
            print("Invalid Selection. Please enter a number")


# ---- DYNAMIC ORCHESTRATOR IMPORT ----
def load_orchestrator(feature):
    # Imports, e.g., app.orchestrators.lead_sniper7
    modname = f"app.orchestrators.{FEATURES[feature]}"

    try:
        return importlib.import_module(modname)

    except ImportError as e:
        print(f"Could not import {modname}: {e}")
        sys.exit(1)


# ---- MAIN CLI ENTRYPOINT ----
def main():
    parser = argparse.ArgumentParser(description="Ops CLI")
    parser.add_argument(
        "-f", "--feature", choices=FEATURES.keys(), help="Feature you wish to run"
    )
    parser.add_argument(
        "--wait-login",
        action="store_true",
        help="Wait for user to log into all accounts before running",
    )
    args = parser.parse_args()

    # If no CLI flag, show interactive menu
    feature = args.feature or select_feature()
    orchestrator = load_orchestrator(feature)

    # Every orchestrator should have a run() function as the entrypoint
    if not hasattr(orchestrator, "run"):
        print(f"{orchestrator.__name__} has no 'run()' function.")
        sys.exit(1)

    try:
        # Run the orchestrator.
        # If run() returns a coroutine (async function), await it with asyncio.
        # If run() is sync, just run it.

        # Remember to update this when we are building API and apps
        # cli_mode as true by default when called from this file (api will omit this)\
        # --------------------------------------------------------------------------
        # Switch out for prod or enhance the base arguments upon calling run
        # result = orchestrator.run(wait_login=args.wait_login, cli_mode=True)
        result = orchestrator.run(wait_login=True, cli_mode=True)
        if asyncio.iscoroutine(result):
            asyncio.run(result)

    except Exception as e:
        print(f"Error running {feature}")
        sys.exit(1)


if __name__ == "__main__":
    main()
