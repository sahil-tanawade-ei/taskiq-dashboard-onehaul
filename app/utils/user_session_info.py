from user_agents import parse
from starlette.requests import Request

import geoip2.database

reader = geoip2.database.Reader('./data/GeoLite2-City.mmdb')


class UserSessionInfo:
    def __init__(self, request: Request):
        self.request = request

    def get_device_info(self, user_agent_string: str) -> dict[str, str]:
        user_agent = parse(user_agent_string)
        return {
            "browser": user_agent.browser.family,
            "browser_version": user_agent.browser.version_string,
            "os": user_agent.os.family,
            "os_version": user_agent.os.version_string,
            "device": user_agent.device.family
        }

    def get_location_from_ip(ip_address: str) -> dict[str, str]:
        try:
            response = reader.city(ip_address)

            return {
                "country": response.country.name,
                "country_iso": response.country.iso_code,
                "region": response.subdivisions.most_specific.name,
                "city": response.city.name,
                "latitude": response.location.latitude,
                "longitude": response.location.longitude
            }
        except geoip2.errors.AddressNotFoundError:
            return {"error": "IP not found in database"}


