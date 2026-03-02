server {
    listen 80;
    listen [::]:80;
    server_name test.gngmeta.com tes.gngmeta.com;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    listen [::]:443 ssl;
    server_name test.gngmeta.com tes.gngmeta.com;

    ssl_certificate /etc/letsencrypt/live/test.gngmeta.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/test.gngmeta.com/privkey.pem;
    include /etc/letsencrypt/options-ssl-nginx.conf;
    ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem;

    root /var/www/test.gngmeta.com;
    index index.html;

    location / {
        try_files $uri $uri/ =404;
    }

    # --- AI SENTINEL ---
    location /aisentinel {
        alias /home/metal/aisentinel;
        index index.html;
        try_files $uri $uri/ /aisentinel/index.html;
    }
    location /aisentinel/assets/ {
        alias /home/metal/aisentinel/assets/;
        try_files $uri =404;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # --- RAG APP ---
    location /rag {
        alias /home/metal/grok-rag/rag;
        index index.html;
        try_files $uri $uri/ /rag/index.html;
        add_header Cache-Control "no-store";
    }
    location /rag/assets/ {
        alias /home/metal/grok-rag/rag/assets/;
        try_files $uri =404;
        expires 1y;
        add_header Cache-Control "public, immutable";
        access_log off;
    }
    location /rag/api/ {
        rewrite ^/rag/api/(.*) /$1 break;
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # --- ONTOLOGY APP ---
    location = /ontology {
        return 301 /oag/;
    }
    location /ontology/ {
        return 301 /oag/;
    }
    location = /oag {
        return 301 /oag/;
    }
    location /oag/ {
        alias /home/metal/ontology/static_root/oag/;
        try_files $uri $uri/ /oag/index.html;
        add_header Cache-Control "no-store, no-cache, must-revalidate, proxy-revalidate, max-age=0";
        expires off;
    }
    location /oag/assets/ {
        alias /home/metal/ontology/static_root/oag/assets/;
        try_files $uri =404;
        expires 1y;
        add_header Cache-Control "public, immutable";
        access_log off;
    }
    location /oag/api/ {
        rewrite ^/oag/api/(.*) /$1 break;
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # --- AI GUARDIAN ---
    location /AI_gd/ {
        root /var/www/test.gngmeta.com;
        index index.html;
        try_files $uri $uri/ /AI_gd/index.html;
        add_header Cache-Control "no-store";
    }
    location /AI_gd/assets/ {
        root /var/www/test.gngmeta.com;
        try_files $uri =404;
        expires 1y;
        add_header Cache-Control "public, immutable";
        access_log off;
    }
}
