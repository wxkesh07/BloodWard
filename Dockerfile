FROM debian:trixie-slim

RUN apt-get update \
  && apt-get install -y --no-install-recommends clang curl ca-certificates \
  && rm -rf /var/lib/apt/lists/*

RUN curl -fsSLO https://github.com/anomalyco/blood/raw/HEAD/tools/install/install.sh \
  && sh install.sh --version 0.0.28 \
  && rm -f install.sh

ENV PATH="/root/.blood/bin:${PATH}"

WORKDIR /src
COPY . .
RUN blood build --release -o /usr/local/bin/bloodward && blood test

ENTRYPOINT ["bloodward"]
