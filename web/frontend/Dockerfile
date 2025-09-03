# Build
FROM node:20-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build
# Serve with Caddy
FROM caddy:2-alpine
WORKDIR /srv
COPY --from=build /app/dist /usr/share/caddy
COPY Caddyfile /etc/caddy/Caddyfile
EXPOSE 8080
CMD ["caddy","run","--config","/etc/caddy/Caddyfile","--watch"]
