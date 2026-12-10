# Examination Management Portal - V2

A full-stack examination scheduling, slot booking, rubric evaluation, and result publishing portal built with **Vue 3**, **Flask**, **SQLAlchemy**, **Redis**, and **Celery**.

## Key Features

- **Role-Based Access Control (JWT):** Separate workflows and dashboards for **Admin**, **Examiner**, and **Student**.
- **Examination & Slot Management:** Admins create courses and exams; Examiners configure time slots and evaluation rubrics; Students search and book available slots.
- **Rubric-Based Evaluation:** Examiners grade students per rubric criterion with remarks, and Admins publish final results.
- **Redis Caching:** Caches student exam listings (`TTL: 60s`) with automatic prefix invalidation when slots are booked or cancelled.
- **Asynchronous Background Jobs (Celery + Beat):**
  - On-demand student booking history **CSV Export** with async status polling.
  - Scheduled **Daily Exam Reminders** (`08:00 AM IST`).
  - Scheduled **Monthly Admin Summary Report** (`1st of every month, 09:00 AM IST`).

## Tech Stack

- **Frontend:** Vue 3, Vite, Bootstrap
- **Backend:** Python Flask, Flask-SQLAlchemy, Flask-JWT-Extended
- **Broker & Cache:** Redis
- **Task Queue:** Celery & Celery Beat

## Prerequisites

- **Python** 3.11+
- **Node.js** 18+ & **npm**
- **Redis Server** (`brew install redis` on macOS or `sudo apt install redis-server` on Linux)

## Quick Start (One Command)

```bash
git clone https://github.com/krlksharan/Examination-Management-Portal-V2
cd "EXAMINATION MANAGEMENT PORTAL V2"
chmod +x run.sh
./run.sh
