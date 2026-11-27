# IDROK — ishga tushirish
Talab: Node.js 22.5+ (qo'shimcha paket kerak emas).

    GOOGLE_CLIENT_ID=<sizning-id>.apps.googleusercontent.com OWNER_EMAILS=siz@gmail.com node server.js

Keyin http://localhost:3000 ni oching. Ma'lumotlar `idrok.db` (SQLite) faylida saqlanadi.
Google Client ID: console.cloud.google.com -> APIs & Services -> Credentials -> OAuth client ID (Web),
"Authorized JavaScript origins" ga sayt manzilini qo'shing.
Zaxira: GET /export (barcha yozuvlar JSON).
