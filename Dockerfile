# Stage 1: Build the React static site
FROM node:20-alpine AS builder

WORKDIR /app

# Install dependencies
COPY package*.json ./
RUN npm install

# Copy source and build
COPY . .
RUN npm run build

# Stage 2: Serve with Nginx
FROM nginx:alpine

# Copy built static files (Vite outputs to dist/)
COPY --from=builder /app/dist /usr/share/nginx/html

# Copy nginx config as a template (PORT is substituted at runtime)
COPY nginx.conf /etc/nginx/conf.d/default.conf.template

# Default PORT to 80 for local Docker usage; Render overrides this to 10000
ENV PORT=80

EXPOSE 80

# Substitute $PORT into the nginx config at container startup
CMD ["/bin/sh", "-c", "envsubst '$PORT' < /etc/nginx/conf.d/default.conf.template > /etc/nginx/conf.d/default.conf && exec nginx -g 'daemon off;'"]
