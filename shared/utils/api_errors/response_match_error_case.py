from httpx import Response

from shared.backend.core.api_error.api_error_case import ApiErrorCase
from shared.backend.core.api_error.api_model.error import BackApiError


def response_match_error_case(
        response: Response,
        api_error_case: ApiErrorCase,
) -> bool:
    try:
        response_case = ApiErrorCase(
            status_code=response.status_code,
            error_code=BackApiError.model_validate(response.json()).error_code
        )
        return response_case == api_error_case
    except Exception as ex:
        return False
