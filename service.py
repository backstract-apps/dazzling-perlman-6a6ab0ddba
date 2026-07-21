from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_employees(
    request: Request,
    db: Session,
):

    query = db.query(models.Employees)

    employees_all = query.all()
    employees_all = (
        [new_data.to_dict() for new_data in employees_all]
        if employees_all
        else employees_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_all": employees_all},
    }
    return res


async def get_rejections(
    request: Request,
    db: Session,
):

    query = db.query(models.Rejections)

    rejections_all = query.all()
    rejections_all = (
        [new_data.to_dict() for new_data in rejections_all]
        if rejections_all
        else rejections_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rejections_all": rejections_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """HeCK1TFjBxT4R0r6QCMmonbbpeAIxO7IYn5isqXlLkI="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhcHVydmEuc21yaXRpK2ZyZWVwbGFuQG1heXNvbi5kZXYiLCAidXNlcl9pZCI6ICIwODNkMjVlZTE4YTY0ODgwYjA3YWU4MTUzNDczZTk5ZSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTEyIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICIwODNkMjVlZTE4YTY0ODgwYjA3YWU4MTUzNDczZTk5ZSIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4NTIyOTQ4MywgImV4cGlyeV90aW1lIjogMTc4NTIyOTQ4M33K4zU7m14-0l3IqFD-J0iJS7v0MZXyqXEJY2NPN8XCC9eayQV0bh7uyhL3wMaFgxLDdgab3e5QuDn4-YhnNvoJ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_f0c2be35c5e74c0e8c865ed641e1b3a2",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_departments(
    request: Request,
    db: Session,
    raw_data: schemas.PostDepartments,
):
    dept_name: str = raw_data.dept_name
    failure_types: str = raw_data.failure_types
    supervisor_employee_id: Union[int, float] = raw_data.supervisor_employee_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "dept_name": dept_name,
        "created_at_dt": created_at_dt,
        "failure_types": failure_types,
        "supervisor_employee_id": supervisor_employee_id,
    }
    new_departments = models.Departments(**record_to_be_added)
    db.add(new_departments)
    db.commit()
    db.refresh(new_departments)
    departments_inserted_record = new_departments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"departments_inserted_record": departments_inserted_record},
    }
    return res


async def get_departments(
    request: Request,
    db: Session,
):

    query = db.query(models.Departments)

    departments_all = query.all()
    departments_all = (
        [new_data.to_dict() for new_data in departments_all]
        if departments_all
        else departments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"departments_all": departments_all},
    }
    return res


async def get_departments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Departments)
    query = query.filter(and_(models.Departments.id == id))

    departments_one = query.first()

    departments_one = (
        (
            departments_one.to_dict()
            if hasattr(departments_one, "to_dict")
            else vars(departments_one)
        )
        if departments_one
        else departments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"departments_one": departments_one},
    }
    return res


async def get_rejections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Rejections)
    query = query.filter(and_(models.Rejections.id == id))

    rejections_one = query.first()

    rejections_one = (
        (
            rejections_one.to_dict()
            if hasattr(rejections_one, "to_dict")
            else vars(rejections_one)
        )
        if rejections_one
        else rejections_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rejections_one": rejections_one},
    }
    return res


async def post_rejections(
    request: Request,
    db: Session,
    raw_data: schemas.PostRejections,
):
    employee_id: Union[int, float] = raw_data.employee_id
    department_id: Union[int, float] = raw_data.department_id
    qr_code: str = raw_data.qr_code
    ticket_type: str = raw_data.ticket_type
    failure_type: str = raw_data.failure_type
    problem_description: str = raw_data.problem_description
    photo_url: str = raw_data.photo_url
    ai_suggestion: str = raw_data.ai_suggestion
    status: str = raw_data.status
    resolution_remark: str = raw_data.resolution_remark
    resolved_by_employee_id: Union[int, float] = raw_data.resolved_by_employee_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "qr_code": qr_code,
        "photo_url": photo_url,
        "employee_id": employee_id,
        "ticket_type": ticket_type,
        "failure_type": failure_type,
        "ai_suggestion": ai_suggestion,
        "created_at_dt": created_at_dt,
        "department_id": department_id,
        "updated_at_dt": updated_at_dt,
        "resolution_remark": resolution_remark,
        "problem_description": problem_description,
        "resolved_by_employee_id": resolved_by_employee_id,
    }
    new_rejections = models.Rejections(**record_to_be_added)
    db.add(new_rejections)
    db.commit()
    db.refresh(new_rejections)
    rejections_inserted_record = new_rejections.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rejections_inserted_record": rejections_inserted_record},
    }
    return res


async def put_rejections_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRejectionsId,
):
    id: str = raw_data.id
    employee_id: Union[int, float] = raw_data.employee_id
    department_id: Union[int, float] = raw_data.department_id
    qr_code: str = raw_data.qr_code
    ticket_type: str = raw_data.ticket_type
    failure_type: str = raw_data.failure_type
    problem_description: str = raw_data.problem_description
    photo_url: str = raw_data.photo_url
    ai_suggestion: str = raw_data.ai_suggestion
    status: str = raw_data.status
    resolution_remark: str = raw_data.resolution_remark
    resolved_by_employee_id: Union[int, float] = raw_data.resolved_by_employee_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Rejections)
    query = query.filter(and_(models.Rejections.id == id))
    rejections_edited_record = query.first()

    if rejections_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "qr_code": qr_code,
            "photo_url": photo_url,
            "employee_id": employee_id,
            "ticket_type": ticket_type,
            "failure_type": failure_type,
            "ai_suggestion": ai_suggestion,
            "created_at_dt": created_at_dt,
            "department_id": department_id,
            "updated_at_dt": updated_at_dt,
            "resolution_remark": resolution_remark,
            "problem_description": problem_description,
            "resolved_by_employee_id": resolved_by_employee_id,
        }.items():
            setattr(rejections_edited_record, key, value)

        db.commit()

        db.refresh(rejections_edited_record)

        rejections_edited_record = (
            rejections_edited_record.to_dict()
            if hasattr(rejections_edited_record, "to_dict")
            else vars(rejections_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rejections_edited_record": rejections_edited_record},
    }
    return res


async def delete_rejections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Rejections)
    query = query.filter(and_(models.Rejections.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        rejections_deleted = record_to_delete.to_dict()
    else:
        rejections_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rejections_deleted": rejections_deleted},
    }
    return res


async def get_employees_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Employees)
    query = query.filter(and_(models.Employees.id == id))

    employees_one = query.first()

    employees_one = (
        (
            employees_one.to_dict()
            if hasattr(employees_one, "to_dict")
            else vars(employees_one)
        )
        if employees_one
        else employees_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_one": employees_one},
    }
    return res


async def post_employees(
    request: Request,
    db: Session,
    raw_data: schemas.PostEmployees,
):
    user_id: Union[int, float] = raw_data.user_id
    phone_number: str = raw_data.phone_number
    full_name: str = raw_data.full_name
    department_id: Union[int, float] = raw_data.department_id
    role: str = raw_data.role
    approval_status: str = raw_data.approval_status
    registered_at_dt: str = convert_to_datetime(raw_data.registered_at_dt)
    approved_by_user_id: Union[int, float] = raw_data.approved_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "full_name": full_name,
        "phone_number": phone_number,
        "created_at_dt": created_at_dt,
        "department_id": department_id,
        "approval_status": approval_status,
        "registered_at_dt": registered_at_dt,
        "approved_by_user_id": approved_by_user_id,
    }
    new_employees = models.Employees(**record_to_be_added)
    db.add(new_employees)
    db.commit()
    db.refresh(new_employees)
    employees_inserted_record = new_employees.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_inserted_record": employees_inserted_record},
    }
    return res


async def put_employees_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEmployeesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    phone_number: str = raw_data.phone_number
    full_name: str = raw_data.full_name
    department_id: Union[int, float] = raw_data.department_id
    role: str = raw_data.role
    approval_status: str = raw_data.approval_status
    registered_at_dt: str = convert_to_datetime(raw_data.registered_at_dt)
    approved_by_user_id: Union[int, float] = raw_data.approved_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Employees)
    query = query.filter(and_(models.Employees.id == id))
    employees_edited_record = query.first()

    if employees_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "full_name": full_name,
            "phone_number": phone_number,
            "created_at_dt": created_at_dt,
            "department_id": department_id,
            "approval_status": approval_status,
            "registered_at_dt": registered_at_dt,
            "approved_by_user_id": approved_by_user_id,
        }.items():
            setattr(employees_edited_record, key, value)

        db.commit()

        db.refresh(employees_edited_record)

        employees_edited_record = (
            employees_edited_record.to_dict()
            if hasattr(employees_edited_record, "to_dict")
            else vars(employees_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_edited_record": employees_edited_record},
    }
    return res


async def delete_employees_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Employees)
    query = query.filter(and_(models.Employees.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        employees_deleted = record_to_delete.to_dict()
    else:
        employees_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_deleted": employees_deleted},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def put_departments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDepartmentsId,
):
    id: str = raw_data.id
    dept_name: str = raw_data.dept_name
    failure_types: str = raw_data.failure_types
    supervisor_employee_id: Union[int, float] = raw_data.supervisor_employee_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Departments)
    query = query.filter(and_(models.Departments.id == id))
    departments_edited_record = query.first()

    if departments_edited_record:
        for key, value in {
            "id": id,
            "dept_name": dept_name,
            "created_at_dt": created_at_dt,
            "failure_types": failure_types,
            "supervisor_employee_id": supervisor_employee_id,
        }.items():
            setattr(departments_edited_record, key, value)

        db.commit()

        db.refresh(departments_edited_record)

        departments_edited_record = (
            departments_edited_record.to_dict()
            if hasattr(departments_edited_record, "to_dict")
            else vars(departments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"departments_edited_record": departments_edited_record},
    }
    return res


async def delete_departments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Departments)
    query = query.filter(and_(models.Departments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        departments_deleted = record_to_delete.to_dict()
    else:
        departments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"departments_deleted": departments_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """HeCK1TFjBxT4R0r6QCMmonbbpeAIxO7IYn5isqXlLkI="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """HeCK1TFjBxT4R0r6QCMmonbbpeAIxO7IYn5isqXlLkI=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
