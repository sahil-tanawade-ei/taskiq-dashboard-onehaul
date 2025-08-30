from starlette.requests import Request

import geoip2.database
from ua_parser import user_agent_parser

ua_string = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36"
parsed = user_agent_parser.Parse(ua_string)

user_agent = {
    "browser": parsed["user_agent"]["family"],
    "browser_version": f"{parsed['user_agent']['major']}.{parsed['user_agent']['minor']}.{parsed['user_agent']['patch']}" if
    parsed["user_agent"]["major"] else None,
    "os": parsed["os"]["family"],
    "os_version": f"{parsed['os']['major']}.{parsed['os']['minor']}.{parsed['os']['patch']}" if parsed["os"][
        "major"] else None,
    "device": parsed["device"]["family"] if parsed["device"]["family"] != "Other" else None
}

print(user_agent)


class UserSessionInfo:
    def __init__(self, request: Request):
        self.request = request

    def get_device_info(self) -> dict[str, str]:
        user_agent_string = self.request.headers.get('User-Agent', '')
        parsed = user_agent_parser.Parse(user_agent_string)

        if parsed:
            user_agent = {
                "browser": parsed["user_agent"]["family"],
                "browser_version": f"{parsed['user_agent']['major']}.{parsed['user_agent']['minor']}.{parsed['user_agent']['patch']}" if
                parsed["user_agent"]["major"] else None,
                "os": parsed["os"]["family"],
                "os_version": f"{parsed['os']['major']}.{parsed['os']['minor']}.{parsed['os']['patch']}" if
                parsed["os"]["major"] else None,
                "device": parsed["device"]["family"] if parsed["device"]["family"] != "Other" else None
            }
        else:
            user_agent = {}

        return user_agent

    def get_location_from_ip(self) -> dict[str, str]:
        reader = geoip2.database.Reader('/Users/gagankumar/Downloads/GeoLite2-City_20250826/GeoLite2-City.mmdb')
        user_ip = self.request.headers.get("X-Forwarded-For", self.request.client.host)
        user_agent = self.request.headers.get('User-Agent', 'response')
        try:
            response = reader.city(user_ip)

            return {
                "country": response.country.name,
                "country_iso": response.country.iso_code,
                "region": response.subdivisions.most_specific.name,
                "city": response.city.name,
                "latitude": response.location.latitude,
                "longitude": response.location.longitude,
                "user_ip": user_ip,
                "user_agent": user_agent
            }
        except geoip2.errors.AddressNotFoundError:
            return {"error": "IP not found in database", "user_ip": user_ip, "user_agent": user_agent}
