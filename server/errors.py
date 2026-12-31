# -*- coding: utf-8 -*-
class ApiError(Exception):
    def __init__(self, status, message, **extra):
        super().__init__(message)
        self.status = status
        self.body = {'ok': False, 'error': message, **extra}
