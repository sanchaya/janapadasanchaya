# ಜನಪದ ಸಂಚಯ · Janapada Sanchaya

Kannada folk songs in one place, each with the source it was taken from. A [Sanchaya](https://sanchaya.org) project.

## Start it on your computer
You need Node.js 22.16 or newer.

```sh
npm install
npm run build
export SITE=janapada SITE_URL=http://localhost:3000
npm run add-vachanas -- data-sources/pilot-halligara.json data/janapada.sqlite3
npm start
```

## Deploy (Coolify or any Docker host)
Use `docker-compose.yaml` (in Coolify, build pack "Docker Compose"). Set `SECRET_KEY` to at least 32 random characters (`openssl rand -hex 32`). `PREVIEW=1` turns off accounts for a public trial.

The site listens on `127.0.0.1:3200` of the server (`HOST_PORT` changes it); point the server's nginx there. The database is kept in the `data` volume.

## Songs and sources
See [data-sources/README.md](data-sources/README.md). A GitHub Actions workflow searches for more each Monday.

## Code and licence
The application is taken from the Node.js app of [sanchaya/vachanasanchaya](https://github.com/sanchaya/vachanasanchaya) (`node/`, commit 11c8a70), licensed GPL-3.0-or-later, with `sites/janapada.js` for this site. In the code, a "vachana" is a song and a "vachanakaara" is a kind of song. More about the code is in [docs/](docs/architecture.md).
