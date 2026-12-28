# Tools your project needs to build and test go in "base", because nothing can be
# downloaded while the agent works or the tests run.
FROM python:3.13-slim AS base
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/* \
    && useradd --uid 1000 --create-home worker \
    && mkdir /workspace /source && chown worker /workspace /source
USER worker

FROM base AS download
USER root
ADD --checksum=sha256:528ca8f31e1260ac12e3a1898227637fec5254fd0286f0b56dbe740b8ba87217 \
    https://github.com/anomalyco/opencode/releases/download/v2.6.7/opencode-linux-x64.tar.gz /opencode.tar.gz
ADD --checksum=sha256:ca3f77c790137bfd1bd0488c945540162f35c236ef6a433e205b93c9da57aef4 --chmod=755 \
    https://github.com/alibaba/open-code-review/releases/download/v1.15.3/opencodereview-linux-amd64 /ocr
RUN tar -xzf /opencode.tar.gz -C /

FROM base AS agent
COPY --from=download /opencode /usr/local/bin/opencode
COPY opencode.json /etc/opencode.json
WORKDIR /workspace

FROM base AS reviewer
COPY --from=download /ocr /usr/local/bin/ocr
WORKDIR /source

FROM base AS steps
COPY steps.py /steps.py
WORKDIR /source
