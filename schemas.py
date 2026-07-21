from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Departments(BaseModel):
    dept_name: str
    failure_types: Optional[str]=None
    supervisor_employee_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadDepartments(BaseModel):
    dept_name: str
    failure_types: Optional[str]=None
    supervisor_employee_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Employees(BaseModel):
    user_id: Optional[Union[int, float]]=None
    phone_number: str
    full_name: str
    department_id: Optional[Union[int, float]]=None
    role: Optional[str]=None
    approval_status: Optional[str]=None
    registered_at_dt: Optional[Any]=None
    approved_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadEmployees(BaseModel):
    user_id: Optional[Union[int, float]]=None
    phone_number: str
    full_name: str
    department_id: Optional[Union[int, float]]=None
    role: Optional[str]=None
    approval_status: Optional[str]=None
    registered_at_dt: Optional[Any]=None
    approved_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Rejections(BaseModel):
    employee_id: Optional[Union[int, float]]=None
    department_id: Optional[Union[int, float]]=None
    qr_code: str
    ticket_type: str
    failure_type: Optional[str]=None
    problem_description: Optional[str]=None
    photo_url: Optional[str]=None
    ai_suggestion: Optional[str]=None
    status: Optional[str]=None
    resolution_remark: Optional[str]=None
    resolved_by_employee_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadRejections(BaseModel):
    employee_id: Optional[Union[int, float]]=None
    department_id: Optional[Union[int, float]]=None
    qr_code: str
    ticket_type: str
    failure_type: Optional[str]=None
    problem_description: Optional[str]=None
    photo_url: Optional[str]=None
    ai_suggestion: Optional[str]=None
    status: Optional[str]=None
    resolution_remark: Optional[str]=None
    resolved_by_employee_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostDepartments(BaseModel):
    dept_name: str = Field(..., max_length=100)
    failure_types: Optional[str]=None
    supervisor_employee_id: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRejections(BaseModel):
    employee_id: Optional[int]=None
    department_id: Optional[int]=None
    qr_code: str = Field(..., max_length=255)
    ticket_type: str = Field(..., max_length=50)
    failure_type: Optional[str]=None
    problem_description: Optional[str]=None
    photo_url: Optional[str]=None
    ai_suggestion: Optional[str]=None
    status: Optional[str]=None
    resolution_remark: Optional[str]=None
    resolved_by_employee_id: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRejectionsId(BaseModel):
    id: str = Field(..., max_length=100)
    employee_id: Optional[int]=None
    department_id: Optional[int]=None
    qr_code: str = Field(..., max_length=255)
    ticket_type: str = Field(..., max_length=50)
    failure_type: Optional[str]=None
    problem_description: Optional[str]=None
    photo_url: Optional[str]=None
    ai_suggestion: Optional[str]=None
    status: Optional[str]=None
    resolution_remark: Optional[str]=None
    resolved_by_employee_id: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEmployees(BaseModel):
    user_id: Optional[int]=None
    phone_number: str = Field(..., max_length=20)
    full_name: str = Field(..., max_length=255)
    department_id: Optional[int]=None
    role: Optional[str]=None
    approval_status: Optional[str]=None
    registered_at_dt: Optional[str]=None
    approved_by_user_id: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEmployeesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    phone_number: str = Field(..., max_length=20)
    full_name: str = Field(..., max_length=255)
    department_id: Optional[Union[int, float]]=None
    role: Optional[str]=None
    approval_status: Optional[str]=None
    registered_at_dt: Optional[str]=None
    approved_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDepartmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    dept_name: str = Field(..., max_length=100)
    failure_types: Optional[str]=None
    supervisor_employee_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDepartmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_departments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRejectionsIdQueryParams(BaseModel):
    """Query parameter validation for get_rejections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRejectionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_rejections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEmployeesIdQueryParams(BaseModel):
    """Query parameter validation for get_employees_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEmployeesIdQueryParams(BaseModel):
    """Query parameter validation for delete_employees_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDepartmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_departments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
