# Trekking Management Application - V2

A web application for managing trekking activities, built for the Modern Application Development II (MAD-II) course project.

Adventure organizations often rely on spreadsheets and manual coordination to manage treks, staff, and participant bookings. This application replaces that with a structured system where **Admins** manage treks and staff, **Trek Staff** manage their assigned treks, and **Users (Trekkers)** can browse, book, and track treks.

By - Saksi Jayvant Davkhar (24f3003504), IITM BS Diploma Student

## Roles

- **Admin** — pre-created superuser. Manages treks, staff, users, and views system-wide stats.
- **Trek Staff** — created by Admin. Manages assigned treks (slots, status, participants).
- **User (Trekker)** — self-registers. Browses, books, and tracks treks.

## Tech Stack

- **Backend:** Flask
- **Frontend:** VueJS
- **Database:** SQLite
- **Caching:** Redis
- **Background Jobs:** Celery + Redis
- **Styling:** Bootstrap

