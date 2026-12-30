ARG SHA=1881c05f01b230414fa4b1fc23f0ac4890a34d1ebdfddbf8e06324dc0bf02ff3
FROM python:3.12-bookworm@sha256:${SHA} AS sources
WORKDIR /build
COPY diethack-www/setup/*.lock diethack-www/setup/fetch.py ./
RUN --mount=type=cache,target=/cache,sharing=locked python fetch.py

FROM scratch
COPY --from=sources /arch/ /
WORKDIR /diethack-www
COPY --from=sources /site/ ./
COPY diethack-www/ ./
RUN --network=none --mount=from=sources,source=/mirror,target=/mirror \
    bash -l /diethack-www/setup/setup.sh
