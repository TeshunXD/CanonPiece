FROM node:22-slim
# Extra fonts, so that names in Japanese, Chinese and Korean show up on the cards.
RUN apt-get update && apt-get install -y --no-install-recommends fonts-noto-cjk && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY package*.json ./
RUN npm ci --omit=dev
COPY . .
ENV DB_PATH=/data/bot.db
CMD ["npm", "start"]
