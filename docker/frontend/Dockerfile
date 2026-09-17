# Multi-stage production image: builds the React SPA, then serves it
# behind nginx alongside a reverse proxy to the Django API.

FROM node:24-alpine AS frontend-builder
WORKDIR /app

COPY frontend/package.json frontend/package-lock.json* ./
RUN npm install

COPY frontend/ ./
RUN npm run build

FROM nginx:1.27-alpine

COPY docker/nginx/nginx.prod.conf /etc/nginx/nginx.conf

COPY --from=frontend-builder /app/dist /usr/share/nginx/html

EXPOSE 80