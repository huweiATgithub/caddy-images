# syntax=docker/dockerfile:1
# CI verifies these defaults against image.json before building.
ARG BUILDER_IMAGE=caddy:2.11.9-builder-alpine@sha256:69a8293c8033dcb916b134efb57d0092ebc9f6aa1535d2dda8bda4e1f3eef003
ARG RUNTIME_IMAGE=caddy:2.11.9-alpine@sha256:fc9cbc100585871d18d4e451cca7021785c90a7006087427ae5ceb3e4efe6424
FROM ${BUILDER_IMAGE} AS builder
ARG BUILD_CADDY_VERSION=2.11.9
ARG PLUGIN_MODULE=github.com/hillgatehq/caddy-storage-gcs
ARG PLUGIN_REVISION=051ed1a9a260547f8dcd84e6fdf141ab27d0ca12
ENV CGO_ENABLED=0
RUN xcaddy build "v${BUILD_CADDY_VERSION}" \
    --with "${PLUGIN_MODULE}@${PLUGIN_REVISION}" \
    --output /usr/bin/caddy \
    && test "$(/usr/bin/caddy version | cut -d ' ' -f 1)" = "v${BUILD_CADDY_VERSION}" \
    && /usr/bin/caddy list-modules | grep -Fx caddy.storage.gcs

# Inherit the official runtime, including command, environment, ports, working
# directory, default config/assets and any volume declarations. Do not redefine them.
FROM ${RUNTIME_IMAGE}
COPY --from=builder /usr/bin/caddy /usr/bin/caddy
# COPY does not preserve file capabilities; restore the official binary capability.
RUN chmod +x /usr/bin/caddy && setcap cap_net_bind_service=+ep /usr/bin/caddy
