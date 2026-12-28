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
# The pilot songs, the kinds of song and data-sources/songs/ are loaded at each start; what is already there is left alone. One that was deleted comes back.
# A song file that fails to load is reported and skipped, so one bad file cannot keep the site down.
# move-kinds.js files waiting songs under the kind their file now gives, before clean-imports.js could take them for missing.
# clean-imports.js runs once per name: it copies the database to data/before-NAME.sqlite3, then takes out imported songs the files no longer have.
CMD ["sh", "-c", "if [ \"$SITE\" = janapada ]; then node --disable-warning=ExperimentalWarning scripts/add-vachanas.js data-sources/pilot-halligara.json \"${DATABASE:-data/janapada.sqlite3}\" && node --disable-warning=ExperimentalWarning scripts/add-kinds.js \"${DATABASE:-data/janapada.sqlite3}\" || exit 1; node --disable-warning=ExperimentalWarning scripts/move-kinds.js \"${DATABASE:-data/janapada.sqlite3}\" || echo \"Could not file the songs under their kinds\"; node --disable-warning=ExperimentalWarning scripts/clean-imports.js 2026-12-28 \"${DATABASE:-data/janapada.sqlite3}\" || echo \"Could not clean the imported songs\"; for f in data-sources/songs/*.json; do [ -e \"$f\" ] || continue; node --disable-warning=ExperimentalWarning scripts/add-vachanas.js \"$f\" \"${DATABASE:-data/janapada.sqlite3}\" || echo \"Could not load $f\"; done; fi; exec node --disable-warning=ExperimentalWarning src/server.js"]
