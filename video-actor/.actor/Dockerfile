FROM apify/actor-node:22
USER root
RUN apk add --no-cache ffmpeg font-noto font-noto-cyrillic fontconfig && fc-cache -f
USER myuser
COPY --chown=myuser:myuser package*.json ./
RUN npm install --omit=dev --omit=optional --no-audit --no-fund
COPY --chown=myuser:myuser . ./
CMD ["npm", "start", "--silent"]
