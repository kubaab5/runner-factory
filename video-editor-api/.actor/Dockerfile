FROM apify/actor-node:22
USER root
RUN apk add --no-cache ffmpeg font-noto fontconfig && fc-cache -f
COPY package*.json ./
RUN npm install --omit=dev --omit=optional --no-audit --no-fund
COPY . ./
RUN chown -R myuser:myuser .
USER myuser
CMD ["npm", "start", "--silent"]
