# Same Node version as .nvmrc and package.json "engines"
FROM node:26-slim

WORKDIR /app

# npm ci installs exactly what package-lock.json lists
COPY package.json package-lock.json ./
RUN npm ci

# The source code is mounted as a volume by docker compose (see docker-compose.yml)
COPY . .

CMD ["npm", "run", "dev"]
