#!/usr/bin/env python3
"""
Interactive phone number lookup using phonenumbers (libphonenumber).
Run: python phone_info_interactive.py
Type a phone number (e.g. +639171234567 or 09171234567). Type 'q' or 'quit' to exit.
"""

import re
import csv
import phonenumbers
from phonenumbers import geocoder, carrier, NumberParseException, PhoneNumberType

DEFAULT_REGION = "PH"  # change if you prefer another default region

TYPE_MAP = {
    PhoneNumberType.FIXED_LINE: "FIXED_LINE",
    PhoneNumberType.MOBILE: "MOBILE",
    PhoneNumberType.FIXED_LINE_OR_MOBILE: "FIXED_LINE_OR_MOBILE",
    PhoneNumberType.TOLL_FREE: "TOLL_FREE",
    PhoneNumberType.PREMIUM_RATE: "PREMIUM_RATE",
    PhoneNumberType.SHARED_COST: "SHARED_COST",
    PhoneNumberType.VOIP: "VOIP",
    PhoneNumberType.PERSONAL_NUMBER: "PERSONAL_NUMBER",
    PhoneNumberType.PAGER: "PAGER",
    PhoneNumberType.UAN: "UAN",
    PhoneNumberType.VOICEMAIL: "VOICEMAIL",
    PhoneNumberType.UNKNOWN: "UNKNOWN"
}

def clean_input(s: str) -> str:
    # Remove spaces, dots, parentheses and dashes but keep plus sign
    s = s.strip()
    s = re.sub(r"[()\s\.-]+", "", s)
    return s

def lookup_number(number_str: str, region_hint: str = DEFAULT_REGION) -> dict:
    cleaned = clean_input(number_str)
    try:
        # Try parse; if number starts with + parse ignores region hint
        num = phonenumbers.parse(cleaned, region_hint)
    except NumberParseException as e:
        return {"error": f"Parse error: {str(e)}", "input": number_str}

    info = {}
    info["input"] = number_str
    info["international_format"] = phonenumbers.format_number(num, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
    info["national_format"] = phonenumbers.format_number(num, phonenumbers.PhoneNumberFormat.NATIONAL)
    info["country_code"] = num.country_code
    info["possible_region"] = geocoder.description_for_number(num, "en") or "Unknown"
    info["carrier"] = carrier.name_for_number(num, "en") or "Unknown"
    info["is_valid"] = phonenumbers.is_valid_number(num)
    info["is_possible"] = phonenumbers.is_possible_number(num)
    info["number_type"] = TYPE_MAP.get(phonenumbers.number_type(num), "UNKNOWN")
    return info

def pretty_print(info: dict):
    if "error" in info:
        print("Error:", info["error"])
        return
    print("-" * 40)
    print("Input:", info["input"])
    print("International:", info["international_format"])
    print("National     :", info["national_format"])
    print("Country code :", info["country_code"])
    print("Region (text):", info["possible_region"])
    print("Carrier      :", info["carrier"])
    print("Valid number?:", info["is_valid"])
    print("Possible?    :", info["is_possible"])
    print("Number type  :", info["number_type"])
    print("-" * 40)

def main():
    print("Interactive phone lookup (phonenumbers).")
    print("Type a phone number (or 'q' to quit). Default region:", DEFAULT_REGION)
    # Optional: ask user to change default region at runtime
    change = input("Change default region? (press Enter to keep, or type region code like US, PH): ").strip()
    region = change.upper() if change else DEFAULT_REGION

    # CSV saving example (disabled by default). To enable, set save_to_csv = True
    save_to_csv = False
    csv_filename = "phone_lookup_results.csv"
    if save_to_csv:
        with open(csv_filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["input", "international", "national", "country_code", "region", "carrier", "is_valid", "is_possible", "type"])

    while True:
        s = input("Enter phone number (or 'q' to quit): ").strip()
        if not s:
            continue
        if s.lower() in ("q", "quit", "exit"):
            print("Bye 👋")
            break

        res = lookup_number(s, region_hint=region)
        pretty_print(res)

        if save_to_csv and "error" not in res:
            with open(csv_filename, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([
                    res["input"],
                    res["international_format"],
                    res["national_format"],
                    res["country_code"],
                    res["possible_region"],
                    res["carrier"],
                    res["is_valid"],
                    res["is_possible"],
                    res["number_type"]
                ])
            print(f"Saved to {csv_filename}")

if __name__ == "__main__":
    main()
