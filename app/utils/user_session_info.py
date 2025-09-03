import geoip2.database
from starlette.requests import Request
from ua_parser import user_agent_parser

from app.constants.enums.user_session_enums import UserSessionDeviceType


class UserSessionInfo:
    def __init__(self, request: Request):
        self.request = request

    def get_device_info(self) -> dict[str, str]:
        user_agent_string = self.request.headers.get('User-Agent', '')
        parsed = user_agent_parser.Parse(user_agent_string)
        device_type = self._get_device_type(parsed)
        if parsed:
            user_agent = {
                "browser": parsed["user_agent"]["family"],
                "browser_version": f"{parsed['user_agent']['major']}.{parsed['user_agent']['minor']}.{parsed['user_agent']['patch']}" if
                parsed["user_agent"]["major"] else None,
                "os": parsed["os"]["family"],
                "os_version": f"{parsed['os']['major']}.{parsed['os']['minor']}.{parsed['os']['patch']}" if
                parsed["os"]["major"] else None,
                "device": parsed["device"]["family"] if parsed["device"]["family"] != "Other" else None,
                "device_type": device_type
            }
        else:
            user_agent = {}

        return user_agent

    def get_location_from_ip(self) -> dict[str, str]:
        user_ip = self.request.headers.get("X-Forwarded-For", self.request.client.host)
        user_agent = self.request.headers.get('User-Agent', 'response')

        try:
            reader = geoip2.database.Reader('./data/GeoLite2-City_20250826/GeoLite2-City.mmdb')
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
        except FileNotFoundError:
            return {"error": "GeoLite2-City.mmdb file not found", "user_ip": user_ip, "user_agent": user_agent}
        except geoip2.errors.AddressNotFoundError:
            return {"error": "IP not found in database", "user_ip": user_ip, "user_agent": user_agent}

    def _get_device_type(self, parsed: dict) -> str:
        device_family = parsed["device"]["family"].lower()

        if any(keyword in device_family for keyword in ["iphone", "android", "phone"]):
            return UserSessionDeviceType.MOBILE.value
        elif any(keyword in device_family for keyword in ["ipad", "tablet", "nexus 7", "kindle"]):
            return UserSessionDeviceType.TABLET.value
        return UserSessionDeviceType.DESKTOP.value
