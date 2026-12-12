# Stage 1: Build the Zola site
FROM ghcr.io/getzola/zola:v0.23.6-alpine AS builder
WORKDIR /app
COPY . .
RUN ["zola", "build"]

# Stage 2: Serve with Caddy
FROM caddy:2-alpine
COPY --from=builder /app/public /srv
COPY <<'EOF' /etc/caddy/Caddyfile
:{$PORT:8080}
root * /srv
encode zstd gzip
file_server
EOF
