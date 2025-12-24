def fetch_exchange_rates():
    # Placeholder implementation for fetching exchange rates
    exchange_rates = {
        "USD": 1.0,

        # Middle East
        "AED": 3.67,
        "SAR": 3.75,
        "QAR": 3.64,
        "OMR": 0.38,
        "KWD": 0.31,
        "BHD": 0.38,
        "JOD": 0.71,

        # Europe
        "EUR": 0.92,
        "GBP": 0.79,
        "CHF": 0.88,
        "DKK": 6.86,
        "SEK": 10.4,
        "NOK": 10.6,
        "PLN": 3.95,
        "CZK": 22.9,
        "HUF": 360,
        "RON": 4.6,

        # Americas
        "CAD": 1.36,
        "MXN": 16.8,
        "BRL": 4.9,
        "ARS": 900,
        "CLP": 930,
        "COP": 3900,

        # Asia
        "INR": 83.0,
        "JPY": 155.0,
        "CNY": 7.2,
        "HKD": 7.83,
        "SGD": 1.35,
        "KRW": 1350,
        "IDR": 15500,
        "MYR": 4.7,
        "PHP": 56,
        "THB": 36,
        "VND": 24500,
        "BDT": 110,
        "PKR": 280,
        "LKR": 305,
        "NPR": 133,

        # Oceania
        "AUD": 1.52,
        "NZD": 1.62,

        # Africa
        "ZAR": 18.5,
        "EGP": 48,
        "NGN": 1550,
        "KES": 160,

        # ---- Everything else unchanged (unknown / skipped) ----
        "AFN": 55, "ALL": 55, "AMD": 55, "ANG": 55, "AOA": 55,
        "AWG": 55, "AZN": 55, "BAM": 55, "BBD": 55, "BGN": 55,
        "BIF": 55, "BMD": 55, "BND": 55, "BOB": 55, "BSD": 55,
        "BTN": 55, "BWP": 55, "BYN": 55, "BZD": 55, "CDF": 55,
        "CRC": 55, "CUP": 55, "CVE": 55, "DJF": 55, "DOP": 55,
        "DZD": 55, "ERN": 55, "ETB": 55, "FJD": 55, "FKP": 55,
        "GEL": 55, "GHS": 55, "GIP": 55, "GMD": 55, "GNF": 55,
        "GTQ": 55, "GYD": 55, "HNL": 55, "HTG": 55, "ILS": 55,
        "IQD": 55, "IRR": 55, "ISK": 55, "JMD": 55, "KGS": 55,
        "KHR": 55, "KMF": 55, "KZT": 55, "LAK": 55, "LBP": 55,
        "LRD": 55, "LSL": 55, "LYD": 55, "MAD": 55, "MDL": 55,
        "MGA": 55, "MKD": 55, "MMK": 55, "MNT": 55, "MOP": 55,
        "MRU": 55, "MUR": 55, "MVR": 55, "MWK": 55, "MZN": 55,
        "NAD": 55, "NIO": 55, "PAB": 55, "PEN": 55, "PGK": 55,
        "PYG": 55, "RSD": 55, "RUB": 55, "RWF": 55, "SCR": 55,
        "SDG": 55, "SHP": 55, "SLE": 55, "SOS": 55, "SRD": 55,
        "SSP": 55, "SVC": 55, "SYP": 55, "SZL": 55, "TJS": 55,
        "TMT": 55, "TND": 55, "TOP": 55, "TRY": 55, "TTD": 55,
        "TWD": 55, "TZS": 55, "UAH": 55, "UGX": 55, "UYU": 55,
        "UZS": 55, "VED": 55, "VES": 55, "VUV": 55, "WST": 55,
        "XAF": 55, "XCD": 55, "XDR": 55, "XOF": 55, "XPF": 55,
        "YER": 55, "ZMW": 55, "ZWG": 55
    }

    return exchange_rates