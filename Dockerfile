# Submodules must be checked out first: git submodule update --init --recursive

# --- build the WebAssembly target ---
FROM emscripten/emsdk:7.0.5 AS build

RUN apt-get update \
    && apt-get install -y --no-install-recommends ninja-build \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . .
RUN python3 scripts/build.py --web --config Release

# --- serve it ---
FROM nginx:1.30-alpine

COPY --from=build /app/build_wasm/game.html /usr/share/nginx/html/index.html
COPY --from=build /app/build_wasm/game.js \
                  /app/build_wasm/game.wasm \
                  /app/build_wasm/game.data \
                  /usr/share/nginx/html/

EXPOSE 80
