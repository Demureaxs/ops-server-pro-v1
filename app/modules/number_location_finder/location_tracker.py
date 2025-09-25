import time, random, os
import phonenumbers
from phonenumbers import geocoder, carrier

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".." ))
PACKS_JSON = os.path.join(PROJECT_ROOT, "app", "configs", "lead-sniper", "packs", "industry_packs.json")

def start_phone_tracer(target):
  """
  Traces a phone number to find its registration location and carrier.
  Note: For mobile numbers, this usually only provides the country.
  """
  print("[+] PhoneTracer v2.1 - OSINT")
  print(f"[+] Target: {target}")
  print("[+] Initialising trace...")

  try:
    phone_number = phonenumbers.parse(target)
    location = geocoder.description_for_number(phone_number, "en")
    service_provider = carrier.name_for_number(phone_number, "en")

    print(f"[+] Location: {location or 'Not found'}")
    print(f"[+] Service Provider: {service_provider or 'Not found'}")
    print("[+] Trace complete")
  except phonenumbers.phonenumberutil.NumberParseException as e:
    print(f"[-] Error: {e}")

start_phone_tracer("+447397193431")