from typing import Any

from requests import Request

from app.constants.enums.user_session_enums import UserSessionDeviceType
from app.utils.user_session_info import UserSessionInfo


def add_user_session_info(request_dto_data: dict[str, Any], request: Request):
    user_session_info = UserSessionInfo(request)
    user_agent = user_session_info.get_device_info()

    request_dto_data["browser"] = user_agent.get("browser", "Unknown")
    request_dto_data["os"] = user_agent.get("os", "Unknown")
    request_dto_data["device"] = user_agent.get("device", "Unknown")
    request_dto_data["device_type"] = user_agent.get("device_type", UserSessionDeviceType.OTHER.value)

    ip_info = user_session_info.get_location_from_ip()

    request_dto_data["user_ip"] = ip_info.get('user_ip')
    request_dto_data["country"] = ip_info.get('country')
    request_dto_data["region"] = ip_info.get('region')
    request_dto_data["city"] = ip_info.get('city')
    request_dto_data["user_agent"] = ip_info.get('user_agent')

    return request_dto_data