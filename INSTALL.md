# TermChat - Ubuntu Server Installation Guide

## Requirements
- Ubuntu 20.04 / 22.04 / 24.04
- Python 3.11+
- Nginx
- Supervisor (optional, for process management)

## Step 1: Update System and Install Dependencies

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install python3.11 python3.11-venv python3-pip nginx git -y
```

## Step 2: Clone or Upload Project

```bash
cd /var/www
sudo mkdir termchat
sudo chown $USER:$USER termchat
cd termchat

# Copy project files here or clone from git
# git clone <your-repo-url> .
```

## Step 3: Create Virtual Environment

```bash
python3.11 -m venv venv
source venv/bin/activate
```

## Step 4: Install Python Dependencies

```bash
pip install django cryptography gunicorn
```

## Step 5: Configure Environment Variables

```bash
# Generate encryption key
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

# Create .env file or export variables
export ENCRYPTION_KEY="your-generated-key-here"
export SECRET_KEY="your-django-secret-key"
export DEBUG=False
```

For permanent configuration, add to `/etc/environment` or create systemd service.

## Step 6: Update Django Settings for Production

Edit `termchat/settings.py`:

```python
DEBUG = False
ALLOWED_HOSTS = ['your-domain.com', 'your-server-ip']
```

## Step 7: Run Migrations

```bash
python manage.py migrate
python manage.py collectstatic --noinput
```

## Step 8: Create Superuser (Optional)

```bash
python manage.py createsuperuser
```

## Step 9: Test with Gunicorn

```bash
gunicorn --bind 0.0.0.0:8000 termchat.wsgi:application
```

## Step 10: Configure Systemd Service

Create `/etc/systemd/system/termchat.service`:

```ini
[Unit]
Description=TermChat Django Application
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/termchat
Environment="ENCRYPTION_KEY=your-encryption-key"
Environment="SECRET_KEY=your-secret-key"
ExecStart=/var/www/termchat/venv/bin/gunicorn --workers 3 --bind unix:/var/www/termchat/termchat.sock termchat.wsgi:application

[Install]
WantedBy=multi-user.target
```

Enable and start service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable termchat
sudo systemctl start termchat
```

## Step 11: Configure Nginx

Create `/etc/nginx/sites-available/termchat`:

```nginx
server {
    listen 80;
    server_name your-domain.com your-server-ip;

    location /static/ {
        alias /var/www/termchat/staticfiles/;
    }

    location / {
        proxy_pass http://unix:/var/www/termchat/termchat.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable site:

```bash
sudo ln -s /etc/nginx/sites-available/termchat /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## Step 12: Set Permissions

```bash
sudo chown -R www-data:www-data /var/www/termchat
sudo chmod -R 755 /var/www/termchat
```

## Step 13: Enable HTTPS (Recommended)

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com
```

## Troubleshooting

### Check service status:
```bash
sudo systemctl status termchat
sudo journalctl -u termchat -f
```

### Check Nginx logs:
```bash
sudo tail -f /var/log/nginx/error.log
```

### Restart services:
```bash
sudo systemctl restart termchat
sudo systemctl restart nginx
```

## File Structure on Server

```
/var/www/termchat/
├── manage.py
├── termchat/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   ├── messenger/
│   ├── templates/
│   └── static/
├── staticfiles/       # Created by collectstatic
├── db.sqlite3         # Database (use PostgreSQL for production)
├── venv/              # Virtual environment
└── termchat.sock      # Gunicorn socket
```

## Production Database (PostgreSQL)

For production, use PostgreSQL instead of SQLite:

```bash
sudo apt install postgresql postgresql-contrib -y
sudo -u postgres createdb termchat
sudo -u postgres createuser termchat_user -P
```

Update `settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'termchat',
        'USER': 'termchat_user',
        'PASSWORD': 'your-password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

Install psycopg2:

```bash
pip install psycopg2-binary
```

## Local DNS Configuration

If you want to access your server by domain name within your local network (e.g., `termchat.local`), you have several options:

### Option 1: Edit /etc/hosts (Single Machine)

On each computer that needs access, edit the hosts file:

**Linux/Mac:**
```bash
sudo nano /etc/hosts
```

**Windows:** (Run Notepad as Administrator)
```
C:\Windows\System32\drivers\etc\hosts
```

Add this line:
```
192.168.1.100    termchat.local
```

Replace `192.168.1.100` with your server's local IP address.

### Option 2: Configure Local DNS Server (dnsmasq)

Install dnsmasq on your Ubuntu server:

```bash
sudo apt install dnsmasq -y
```

Edit configuration:
```bash
sudo nano /etc/dnsmasq.conf
```

Add these lines:
```
# Local domain
local=/local/
domain=local

# Define local hostname
address=/termchat.local/192.168.1.100

# Listen on local network interface
listen-address=192.168.1.100
listen-address=127.0.0.1

# Upstream DNS servers
server=8.8.8.8
server=8.8.4.4
```

Restart dnsmasq:
```bash
sudo systemctl restart dnsmasq
sudo systemctl enable dnsmasq
```

Configure other devices to use your server as DNS (set DNS to `192.168.1.100`).

### Option 3: Router-Level DNS

Most routers support custom DNS entries:

1. Access your router admin panel (usually `192.168.1.1`)
2. Find DNS or DHCP settings
3. Add a static DNS entry:
   - Hostname: `termchat.local`
   - IP: `192.168.1.100`

### Option 4: Pi-hole (Advanced)

If you use Pi-hole for network-wide ad blocking:

```bash
# Add to /etc/pihole/custom.list
192.168.1.100 termchat.local
```

Restart Pi-hole:
```bash
pihole restartdns
```

### Update Django Settings

Don't forget to add your local domain to `ALLOWED_HOSTS`:

```python
ALLOWED_HOSTS = ['termchat.local', '192.168.1.100', 'localhost']
```

### Update Nginx Configuration

Update server_name in Nginx config:

```nginx
server {
    listen 80;
    server_name termchat.local 192.168.1.100;
    # ... rest of config
}
```

### Verify DNS Resolution

Test from any machine on your network:

```bash
# Linux/Mac
ping termchat.local
nslookup termchat.local

# Windows
ping termchat.local
nslookup termchat.local
```

You should see the IP address `192.168.1.100` (your server's IP).
