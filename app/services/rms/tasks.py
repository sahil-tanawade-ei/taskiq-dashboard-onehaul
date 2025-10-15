from app.services.rms.commands.create_rms_data_matching_result import CreateRmsDataMatchingResult
from app.services.rms.commands.get_rate_detail import GetRateDetail

GetRateDetail.as_task()

CreateRmsDataMatchingResult.as_task()