from fastapi import HTTPException

class CustomExceptionA(HTTPException):
    def __init__(self, detail: str = "Error Type A occurred"):
        super().__init__(status_code=400, detail=detail)

class CustomExceptionB(HTTPException):
    def __init__(self, detail: str = "Resource not found (Type B)"):
        super().__init__(status_code=404, detail=detail)