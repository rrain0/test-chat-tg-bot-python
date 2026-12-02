from shared.backend.core.api_error.api_error_case import ApiErrorCase


username_exists_error_case = ApiErrorCase(
    status_code=400, # HTTP 400 BadRequest,
    error_code="USERNAME_EXISTS",
    error_msg="User with this username already exists",
)
