# Pulse

> A full-stack crypto market alert platform built with FastAPI, PostgreSQL, and Next.js.

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)]()
[![FastAPI](https://img.shields.io/badge/FastAPI-Latest-009688.svg)]()
[![Next.js](https://img.shields.io/badge/Next.js-15-black.svg)]()
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-336791.svg)]()
[![TypeScript](https://img.shields.io/badge/TypeScript-5.x-3178C6.svg)]()
[![License](https://img.shields.io/badge/License-MIT-green.svg)]()

## Overview

Pulse is a full-stack web application that allows users to create and manage cryptocurrency price alerts through a secure dashboard.

The project was built as part of a Backend Developer Internship assignment with a strong emphasis on backend engineering principles including authentication, authorization, REST API design, database architecture, validation, clean architecture, and frontend integration.

Unlike a simple CRUD application, Pulse is designed using production-oriented software engineering practices such as layered architecture, JWT authentication, repository/service separation, centralized error handling, and modular project organization.

---

## Features

### Backend

- JWT Authentication
- Secure Password Hashing
- User Registration & Login
- Role-Based Access Control (User/Admin)
- Alert CRUD APIs
- Request Validation
- Centralized Error Handling
- RESTful API Design
- API Versioning
- Swagger Documentation
- PostgreSQL Database
- Alembic Database Migrations
- Structured Logging
- Modular Architecture

### Frontend

- Modern Next.js Dashboard
- User Authentication
- Protected Routes
- Alert Management
- Responsive Design
- Dark Mode
- Form Validation
- Loading States
- Error Handling
- Toast Notifications

### Security

- JWT Authentication
- Password Hashing
- Input Validation
- Role-Based Authorization
- CORS Protection
- Security Headers
- Request Validation

---

## Tech Stack

### Backend

| Technology | Purpose |
|------------|---------|
| FastAPI | REST API Framework |
| Python 3.13 | Programming Language |
| PostgreSQL | Database |
| SQLAlchemy 2.0 | ORM |
| Alembic | Database Migrations |
| Pydantic v2 | Validation |
| JWT | Authentication |
| Loguru | Logging |

### Frontend

| Technology | Purpose |
|------------|---------|
| Next.js 15 | React Framework |
| TypeScript | Type Safety |
| Tailwind CSS | Styling |
| shadcn/ui | UI Components |
| React Hook Form | Forms |
| Zod | Validation |
| Axios | API Client |
| TanStack Query | Server State |
| Framer Motion | Animations |

---

# Architecture

```
                    Next.js Frontend
                            │
                            │ REST API
                            ▼
                    FastAPI Backend
                            │
              ┌─────────────┴─────────────┐
              │                           │
        Authentication              Alert Module
              │                           │
              └─────────────┬─────────────┘
                            ▼
                    Service Layer
                            ▼
                  Repository Layer
                            ▼
                     PostgreSQL
```

---

# Project Structure

```
Pulse
│
├── backend
│   ├── alembic
│   ├── app
│   │   ├── api
│   │   ├── clients
│   │   ├── config
│   │   ├── core
│   │   ├── db
│   │   ├── middleware
│   │   ├── models
│   │   ├── repositories
│   │   ├── schemas
│   │   ├── services
│   │   ├── utils
│   │   └── workers
│   ├── tests
│   └── requirements.txt
│
├── frontend
│   ├── app
│   ├── components
│   ├── hooks
│   ├── lib
│   ├── providers
│   ├── services
│   ├── types
│   └── middleware.ts
│
├── docs
└── README.md
```

---

# Database Design

## User

- id
- name
- email
- password
- role
- created_at
- updated_at

## Alert

- id
- asset
- condition
- target_price
- status
- owner_id
- created_at
- updated_at

---

# REST API

## Authentication

```
POST   /api/v1/auth/register

POST   /api/v1/auth/login

GET    /api/v1/auth/me
```

## Alerts

```
GET     /api/v1/alerts

GET     /api/v1/alerts/{id}

POST    /api/v1/alerts

PATCH   /api/v1/alerts/{id}

DELETE  /api/v1/alerts/{id}
```

## Admin

```
GET    /api/v1/admin/users

GET    /api/v1/admin/alerts

GET    /api/v1/admin/stats
```

---

# Authentication Flow

```
User

↓

Register

↓

Password Hashing

↓

Store in Database

↓

Login

↓

JWT Token Generated

↓

Protected API Access

↓

Authorization Middleware

↓

Role Validation
```

---

# Getting Started

## Clone Repository

```bash
git clone <repository-url>

cd Pulse
```

---

## Backend

```bash
cd backend

python -m venv .venv

source .venv/bin/activate

pip install -r requirements.txt
```

Run migrations

```bash
alembic upgrade head
```

Start server

```bash
uvicorn app.main:app --reload
```

---

## Frontend

```bash
cd frontend

npm install

npm run dev
```

---

# Environment Variables

Backend

```
DATABASE_URL=

JWT_SECRET=

JWT_ALGORITHM=HS256

ACCESS_TOKEN_EXPIRE_MINUTES=60
```

Frontend

```
NEXT_PUBLIC_API_URL=
```

---

# API Documentation

Interactive API documentation is automatically available via Swagger.

```
http://localhost:8000/docs
```

---

# Testing

Run backend tests

```bash
pytest
```

---

# Future Improvements

- Redis Caching
- Docker Deployment
- CI/CD Pipeline
- WebSocket Notifications
- Email Notifications
- Price Charts
- Alert Analytics
- Mobile Responsive Enhancements

---

# Scalability

The project follows a modular architecture where every feature is isolated into dedicated layers.

Current architecture supports:

- New feature modules
- Database migrations
- Role expansion
- Horizontal scaling
- API versioning
- Additional authentication providers

This structure can be extended into a microservice architecture as the application grows.

---

# Why This Project?

This project demonstrates practical backend engineering concepts commonly used in production systems.

Highlights include:

- Clean Architecture
- REST API Design
- JWT Authentication
- Role-Based Access Control
- PostgreSQL Database Design
- Repository & Service Pattern
- Request Validation
- Error Handling
- Modular Code Organization
- Frontend Integration

---

# Assignment Coverage

| Requirement | Status |
|------------|--------|
| User Authentication | ✅ |
| JWT Authentication | ✅ |
| Password Hashing | ✅ |
| Role-Based Access | ✅ |
| CRUD APIs | ✅ |
| Validation | ✅ |
| Error Handling | ✅ |
| API Documentation | ✅ |
| PostgreSQL Database | ✅ |
| Frontend Integration | ✅ |
| Scalable Architecture | ✅ |

---


# Author

**Vamshi Shyamala**

GitHub: https://github.com/vamshi-vamsharaj

LinkedIn: https://linkedin.com/in/vamshi-shyamala

Portfolio: https://vamshi-dev.netlify.app/
