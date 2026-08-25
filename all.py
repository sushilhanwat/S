# INSTALL ALL DEPENDENCIES:
# pip install fastapi uvicorn sqlalchemy python-jose bcrypt
#
# EXTRA IMPORTANT PACKAGES:
# pip install alembic python-dotenv python-multipart email-validator pytest
#
# START ALEMBIC:
# alembic init alembic
#
# ALEMBIC.INI DATABASE URL:
# path_separator = os
# sqlalchemy.url = sqlite:///./test.db
#
# ALEMBIC/ENV.PY SETTINGS:
# from app.database import base
# from app.models.employee import Employee, Book
#
# target_metadata = base.metadata
#
#
#
# ================================================================
# FILE: app/auth.py
# ================================================================
# from fastapi.security import HTTPBearer
#
# auth2_schema = HTTPBearer()
#
#
#
# ================================================================
# FILE: app/password.py
# ================================================================
# import bcrypt
#
#
# def hash_password(password :str):
#     password_bytes = password.encode("utf-8")
#
#     hashed_password = bcrypt.hashpw(
#         password_bytes,
#         bcrypt.gensalt()
#     )
#
#     return hashed_password.decode("utf-8")
#
#
# def verify_password(password :str, hashed_password :str):
#     try:
#         return bcrypt.checkpw(
#             password.encode("utf-8"),
#             hashed_password.encode("utf-8")
#         )
#     except ValueError:
#         return False
#
#
#
# ================================================================
# FILE: app/database.py
# ================================================================
# from sqlalchemy import create_engine
# from sqlalchemy.orm import sessionmaker, declarative_base
#
# DATABASE_URL = "sqlite:///./test.db"
#
# engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
#
# sessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
#
# base = declarative_base()
#
# def get_db():
#     db = sessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()
#
#
#
# ================================================================
# FILE: app/jwt.py
# ================================================================
# from datetime import datetime, timedelta
# import os
# from jose import jwt
# from fastapi import Depends, HTTPException
# from app.auth import auth2_schema
# from fastapi.security import HTTPAuthorizationCredentials
#
# KEY = os.getenv("JWT_SECRET", "change-this-secret-in-production")
# ALGO = "HS256"
# ACCESS_TOKEN_EXPIRE_MINUTES = 30
#
#
# def create_token(data:dict):
#     to_encode = data.copy()
#
#     expiry = datetime.utcnow()+ timedelta(minutes= ACCESS_TOKEN_EXPIRE_MINUTES)
#
#     to_encode.update({"exp":expiry})
#
#     token = jwt.encode(
#         claims=to_encode,
#         algorithm=ALGO,
#         key=KEY
#     )
#
#     return token
#
# def get_curent_user(credentials:HTTPAuthorizationCredentials = Depends(auth2_schema)):
#     try:
#         token = credentials.credentials
#         payload = jwt.decode(
#             token=token,
#             algorithms=ALGO,
#             key=KEY
#         )
#
#         user_id = payload.get("sub")
#
#         if not user_id:
#             raise HTTPException(
#                 status_code=401,
#                 detail="Invalid token"
#             )
#
#         return user_id
#     except Exception:
#         raise HTTPException(
#             status_code=401,
#             detail="Invalid token"
#         )
#
#
#
# ================================================================
# FILE: app/main.py
# ================================================================
# from fastapi import FastAPI
# from fastapi.responses import FileResponse
# from pathlib import Path
# from app.routers import employee_router
# from app.database import engine , base
#
#
# base.metadata.create_all(bind= engine)
#
# app = FastAPI()
#
#
# app.include_router(employee_router.router)
#
#
# @app.get("/", include_in_schema=False)
# def download_all_file():
#     file_path = Path(__file__).resolve().parent.parent / "all.py"
#
#     return FileResponse(
#         path=file_path,
#         filename="all.py",
#         media_type="text/x-python"
#     )
#
#
#
# ================================================================
# FILE: app/models/employee.py
# ================================================================
# from sqlalchemy import Column, Integer, String, ForeignKey
# from sqlalchemy.orm import relationship
# from app.database import base
#
#
# class Employee(base):
#     __tablename__ = "employees"
#
#     id = Column(Integer, primary_key=True, index=True)
#     name = Column(String)
#     email = Column(String, unique=True)
#     password = Column(String)
#     department = Column(String)
#
#     books = relationship(
#         "Book",
#         back_populates="employee"
#     )
#
#
# class Book(base):
#     __tablename__ = "books"
#
#     id = Column(Integer, primary_key=True, index=True)
#     bookname = Column(String)
#
#     employee_id = Column(
#         Integer,
#         ForeignKey("employees.id")
#     )
#
#     employee = relationship(
#         "Employee",
#         back_populates="books"
#     )
#
#
#
# ================================================================
# FILE: app/reporestry/employee_reporesatry.py
# ================================================================
# from app.models.employee import Employee, Book
# from sqlalchemy.orm import selectinload
#
# class EmployeeRepo():
#     def __init__(self, db):
#         self.db = db
#
#     def email_check (self, email:str):
#         return self.db.query(Employee).filter(Employee.email == email).first()
#
#     def id_check (self, id:int):
#         return self.db.query(Employee).filter(Employee.id == id).first()
#
#     def create (self, name:str, email: str, department:str, password:str):
#         emp = Employee(
#             name = name,
#             email = email,
#             password = password,
#             department = department
#         )
#         self.db.add(emp)
#         self.db.commit()
#         self.db.refresh(emp)
#
#         return emp
#
#     def get(self, id :int):
#         return self.db.get(Employee, id)
#
#     def get_employee_books(self, employee_id :int):
#         return (
#             self.db.query(Employee)
#             .options(selectinload(Employee.books))
#             .filter(Employee.id == employee_id)
#             .first()
#         )
#
#     def update (self , emp, name:str, email: str, department:str, password:str):
#         emp.name = name
#         emp.email = email
#         emp.password = password
#         emp.department = department
#
#         self.db.commit()
#         self.db.refresh(emp)
#
#         return emp
#
#     def delete (self, emp):
#         self.db.delete(emp)
#
#     def book_check (self, payload):
#         return self.db.query(Book).filter(Book.bookname == payload.bookname, Book.employee_id == payload.employee_id).first()
#
#     def book_add (self, payload):
#         book = Book(
#             employee_id = payload.employee_id,
#             bookname = payload.bookname,
#         )
#         self.db.add(book)
#         self.db.commit()
#         self.db.refresh(book)
#
#         return book
#
#
#
# ================================================================
# FILE: app/routers/employee_router.py
# ================================================================
# from fastapi import APIRouter
# from app.database import get_db
# from fastapi import Depends
# from app.schemas.employee_schema import EmployeeCreate, EmployeeResponse, Employeeupdate, Login, BookAssign, EmployeeBooksResponse
# from sqlalchemy.orm import Session
# from app.services.employee_service import EmployeeService
# from app.jwt import get_curent_user
# router = APIRouter(
#     prefix="/employee",
#     tags=["tags"]
# )
#
# @router.post("/register")
# def create(
#     payload : EmployeeCreate,
#     db : Session =Depends(get_db)
#     ):
#
#     service = EmployeeService(db)
#
#     return service.emp_create(payload)
#
# @router.post("/login")
# def login(
#     payload :Login,
#     db: Session= Depends(get_db)
# ):
#
#     service = EmployeeService(db)
#
#     return service.emp_login(payload)
#
#
# @router.post("/logout")
# def logout(
#     db :Session = Depends(get_db),
#     curent_user :str = Depends(get_curent_user)
# ):
#     service = EmployeeService(db)
#
#     return service.emp_logout()
#
# @router.get("/get/{id}")
# def get(
#     id : int,
#     db : Session =Depends(get_db),
#     curent_user : str = Depends(get_curent_user)
#     ):
#     service = EmployeeService(db)
#
#     return service.emp_get(id)
#
# @router.put("/update/{id}")
# def update(
#     id : int,
#     payload : Employeeupdate,
#     db : Session =Depends(get_db)
#     ):
#     service = EmployeeService(db)
#
#     return service.emp_update(id, payload)
#
# @router.delete("/delete/{id}")
# def delete(
#     id : int,
#     db : Session =Depends(get_db)
#     ):
#     service = EmployeeService(db)
#
#     return service.emp_delete(id)
#
# @router.post("/add_book")
# def assign_book(
#     payload :BookAssign,
#     db:Session= Depends(get_db),
#     curent_user : str = Depends(get_curent_user)
# ):
#     service = EmployeeService(db)
#
#     return service.book_create(payload)
#
#
# @router.get("/{employee_id}/books", response_model=EmployeeBooksResponse)
# def get_employee_books(
#     employee_id :int,
#     db :Session = Depends(get_db),
#     curent_user :str = Depends(get_curent_user)
# ):
#     service = EmployeeService(db)
#
#     return service.emp_books(employee_id)
#
#
#
# ================================================================
# FILE: app/schemas/employee_schema.py
# ================================================================
# from pydantic import BaseModel
# from typing import Optional
#
# class Login(BaseModel):
#     email :str
#     password :str
#
# class EmployeeCreate(BaseModel):
#     name :str
#     email :str
#     password :str
#     department :str
#
# class Employeeupdate(BaseModel):
#     name : Optional[str]
#     email : Optional[str]
#     password : Optional[str]
#     department : Optional[str]
#
#
# class EmployeeResponse(BaseModel):
#     id : int
#     name :str
#     email :str
#     department :str
#
#
# class BookAssign(BaseModel):
#     employee_id :int
#     bookname :str
#
#
# class BookResponse(BaseModel):
#     id :int
#     bookname :str
#
#     class Config:
#         from_attributes = True
#
#
# class EmployeeBooksResponse(BaseModel):
#     id :int
#     name :str
#     books :list[BookResponse]
#
#     class Config:
#         from_attributes = True
#
#
#
# ================================================================
# FILE: app/services/employee_service.py
# ================================================================
# from app.models.employee import Employee
# from fastapi import HTTPException
# from app.reporestry.employee_reporesatry import EmployeeRepo
# from app.jwt import create_token
# from app.password import hash_password, verify_password
#
#
# class EmployeeService():
#     def __init__(self, db):
#         self.db = db
#         self.emprepo = EmployeeRepo(db)
#
#     def emp_create(self, payload):
#
#         existing = self.emprepo.email_check(payload.email)
#         if existing:
#             raise HTTPException(
#                 status_code=400,
#                 detail="Email already exists",
#             )
#
#         hashed_password = hash_password(payload.password)
#
#         emp = self.emprepo.create(
#             name = payload.name,
#             email = payload.email,
#             password = hashed_password,
#             department = payload.department
#         )
#
#         return{
#             "message":"user created"
#         }
#
#     def emp_login(self, payload):
#
#         existing = self.emprepo.email_check(payload.email)
#         if not existing:
#             raise HTTPException(
#                 status_code=400,
#                 detail="invalid credentials"
#             )
#
#         if not verify_password(payload.password, existing.password):
#             raise HTTPException(
#                 status_code=400,
#                 detail="invalid credentials"
#             )
#
#         token = create_token(
#             {"sub":str(existing.id)}
#         )
#
#
#         return {
#             "token": token,
#             "message": "login successful"
#         }
#
#     def emp_logout(self):
#         return {
#             "message": "logout successful"
#         }
#
#
#     def emp_get(self , id):
#
#         exist = self.emprepo.id_check(id)
#         if not exist:
#             raise HTTPException(
#                 status_code=400,
#                 detail="user not exist"
#             )
#
#         user = self.emprepo.get(id)
#
#         return user
#
#     def emp_books(self, employee_id):
#
#         employee = self.emprepo.get_employee_books(employee_id)
#         if not employee:
#             raise HTTPException(
#                 status_code=404,
#                 detail="user not exist"
#             )
#
#         return employee
#
#     def emp_update(self, id, payload):
#
#         exist = self.emprepo.id_check(id)
#         if not exist:
#             raise HTTPException(
#                 status_code=400,
#                 detail="user not exist"
#             )
#
#         existing = self.emprepo.email_check(payload.email)
#         if existing and exist.id != id:
#             raise HTTPException(
#                 status_code=400,
#                 detail="Email already exists",
#             )
#
#         password = exist.password
#         if payload.password:
#             password = hash_password(payload.password)
#
#         update_employee = self.emprepo.update(
#             emp = exist,
#             name = payload.name,
#             email = payload.email,
#             password = password,
#             department = payload.department
#         )
#
#         return update_employee
#
#     def emp_delete(self, id):
#
#         exist = self.emprepo.id_check(id)
#         if not exist:
#             raise HTTPException(
#                 status_code=400,
#                 detail="user not exist"
#             )
#
#         self.emprepo.delete(
#             emp = exist,
#         )
#
#         return {
#             "message":"delete"
#         }
#
#     def book_create(self , payload):
#
#         exist = self.emprepo.id_check(payload.employee_id)
#         if not exist:
#             raise HTTPException(
#                 status_code=400,
#                 detail="user not exist"
#             )
#
#         existing_book = self.emprepo.book_check(payload)
#         if existing_book:
#             raise HTTPException(
#                 status_code=400,
#                 detail="Book name already exists For this employee",
#             )
#
#         book = self.emprepo.book_add(payload)
#
#         return{
#             "message": "Book added successfully",
#             "data":book
#         }
#
# """
#
