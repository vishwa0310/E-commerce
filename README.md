# ShopEasy - Django REST + MySQL + Razorpay E-Commerce

Stack: HTML, CSS, Bootstrap 5, JavaScript (fetch) | Python, Django, DRF, JWT | MySQL | Razorpay

## 1. Setup (Windows commands; on Mac/Linux use `python3` and `source venv/bin/activate`)

```bash
cd ecommerce_project
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
`mysqlclient` install aagala-na: Windows-la `pip install mysqlclient` wheel vandhurum; Linux-la `sudo apt install libmysqlclient-dev pkg-config build-essential` first.

## 2. MySQL database
```sql
CREATE DATABASE ecommerce_db1 CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

## 3. Environment variables
Copy `.env.example` to `.env`, fill DB password and Razorpay TEST keys (Razorpay dashboard -> Settings -> API Keys, Test Mode).

## 4. Migrations (custom User model, so run makemigrations with app names)
```bash
python manage.py makemigrations accounts categories products addresses cart wishlist orders payments
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Open http://127.0.0.1:8000/ . Superuser login: use the **email** + password on /login/. Then open /dashboard/ to add categories and products.

## 5. Razorpay test payment
Card: 4111 1111 1111 1111, any future expiry, any CVV, OTP 1234 (or use test UPI `success@razorpay`).

## 6. API endpoints (test in Postman)
Header for protected APIs: `Authorization: Bearer <access_token>`

| Method | URL | Body | Auth |
|---|---|---|---|
| POST | /api/auth/register/ | username,email,first_name,last_name,phone,password,password2 | - |
| POST | /api/auth/login/ | email,password | - |
| POST | /api/auth/token/refresh/ | refresh | - |
| POST | /api/auth/logout/ | refresh | user |
| GET/PATCH | /api/auth/profile/ | first_name,last_name,phone | user |
| GET | /api/categories/ | | - |
| POST/PATCH/DELETE | /api/categories/ , /api/categories/<id>/ | name | admin |
| GET | /api/products/?search=&category=&min_price=&max_price=&in_stock=true&ordering=price&page=1 | | - |
| GET | /api/products/<id>/ | | - |
| POST/PATCH/DELETE | /api/products/ , /api/products/<id>/ | category,name,price,stock,description,image(form-data) | admin |
| GET | /api/cart/ | | user |
| POST | /api/cart/items/ | product_id,quantity | user |
| PATCH/DELETE | /api/cart/items/<item_id>/ | quantity | user |
| DELETE | /api/cart/clear/ | | user |
| GET/POST | /api/wishlist/ | product_id | user |
| DELETE | /api/wishlist/<product_id>/ | | user |
| GET/POST | /api/addresses/ | full_name,phone,line1,line2,city,state,pincode | user |
| PUT/PATCH/DELETE | /api/addresses/<id>/ | | user |
| GET | /api/orders/ | | user |
| POST | /api/orders/ | address_id (cart becomes order, stock reduces) | user |
| GET | /api/orders/<id>/ | | user |
| POST | /api/orders/<id>/cancel/ | | user |
| GET | /api/orders/admin/all/ | | admin |
| PATCH | /api/orders/<id>/status/ | status | admin |
| POST | /api/payments/create/ | order_id | user |
| POST | /api/payments/verify/ | razorpay_order_id,razorpay_payment_id,razorpay_signature | user |
| POST | /api/payments/failed/ | razorpay_order_id | user |
| GET | /api/payments/status/<order_id>/ | | user |
| GET | /api/dashboard/stats/ | | admin |

## 7. Security notes
- Secrets only in `.env` (ignored by Git). Razorpay SECRET never reaches the browser.
- Payment is trusted only after the server verifies the Razorpay HMAC signature.
- Order total is calculated on the server from DB prices, never from the browser.
- Users can only access their own cart, addresses, orders and payments.
- Passwords hashed by Django; login/register throttled (20/min).
- Tokens are kept in localStorage for simplicity. For production consider httpOnly cookies, HTTPS and a Razorpay webhook as a backup confirmation.
