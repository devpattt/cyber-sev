import phonenumbers
from phonenumbers import geocoder, carrier, NumberParseException, PhoneNumberType

def lookup_number(number_str, region_hint=None):
    try:
        if region_hint:
            num = phonenumbers.parse(number_str, region_hint)
        else:
            num = phonenumbers.parse(number_str)
    except NumberParseException as e:
        return {"error": str(e)}

    num_type_code = phonenumbers.number_type(num)

    # Convert the int type code to a readable string
    type_map = {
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

    info = {
        "international_format": phonenumbers.format_number(num, phonenumbers.PhoneNumberFormat.INTERNATIONAL),
        "national_format": phonenumbers.format_number(num, phonenumbers.PhoneNumberFormat.NATIONAL),
        "country_code": num.country_code,
        "possible_region": geocoder.description_for_number(num, "en"),
        "carrier": carrier.name_for_number(num, "en"),
        "is_valid": phonenumbers.is_valid_number(num),
        "number_type": type_map.get(num_type_code, "UNKNOWN")
    }

    return info


if __name__ == "__main__":
    examples = ["+639171234567", "09171234567", "+442071838750"]
    for e in examples:
        print("Input:", e)
        print(lookup_number(e, region_hint="PH"))
        print("-" * 40)
