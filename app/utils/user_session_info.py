from user_agents import parse
from starlette.requests import Request

import geoip2.database


class UserSessionInfo:
    def __init__(self, request: Request):
        self.request = request

    def get_device_info(self) -> dict[str, str]:
        user_agent_string = self.request.headers.get('User-Agent', '')
        user_agent = parse(user_agent_string)

        if user_agent:
            user_agent = {
                "browser": user_agent.browser.family,
                "browser_version": user_agent.browser.version_string,
                "os": user_agent.os.family,
                "os_version": user_agent.os.version_string,
                "device": user_agent.device.family
            }
        else:
            user_agent = {}

        return user_agent

    def get_location_from_ip(self) -> dict[str, str]:
        reader = geoip2.database.Reader('./data/GeoLite2-City_20250826/GeoLite2-City.mmdb')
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
