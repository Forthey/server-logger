from fastapi import HTTPException, status


class HTTPUnprocessableEntityException(HTTPException):
    def __init__(self, detail):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail
        )
