# --- Étape 1 : build de la SPA React ------------------------------------
FROM node:20-alpine AS build
WORKDIR /app

# L'URL de l'API est injectée au build (chemin relatif servi par Nginx)
ARG VITE_API_BASE_URL=/api/v1
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL

COPY package.json package-lock.json* ./
RUN npm install
COPY . .
RUN npm run build

# --- Étape 2 : service Nginx --------------------------------------------
FROM nginx:1.25-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY proxy_headers.conf /etc/nginx/proxy_headers.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
