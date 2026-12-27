# For Coolify or any Docker host. Base directory: /. Port: 3000.
# Set SECRET_KEY and SITE_URL, and keep /app/data on a persistent volume: it holds the database.
FROM node:24-slim AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY . .
RUN npm run build && npm prune --omit=dev

FROM node:24-slim
WORKDIR /app
ENV NODE_ENV=production SITE=janapada HOST=0.0.0.0 PORT=3000 TRUST_PROXY=uniquelocal SITE_URL=http://localhost:3000
COPY --from=build /app ./
RUN mkdir -p data && chown node:node data
USER node
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
  CMD node -e "fetch('http://127.0.0.1:'+process.env.PORT+'/').then(r=>process.exit(r.ok?0:1),()=>process.exit(1))"
# The pilot songs and the kinds of song are loaded at each start; what is already there is left alone. One that was deleted comes back.
CMD ["sh", "-c", "if [ \"$SITE\" = janapada ]; then node --disable-warning=ExperimentalWarning scripts/add-vachanas.js data-sources/pilot-halligara.json \"${DATABASE:-data/janapada.sqlite3}\" && node --disable-warning=ExperimentalWarning scripts/add-kinds.js \"${DATABASE:-data/janapada.sqlite3}\" || exit 1; fi; exec node --disable-warning=ExperimentalWarning src/server.js"]
