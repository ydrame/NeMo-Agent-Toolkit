# SPDX-FileCopyrightText: Copyright (c) 2024-2025, NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
# ... (votre licence)

ARG AIQ_VERSION=0.0.1
ARG BASE_IMAGE_URL=nvcr.io/nvidia/base/ubuntu
ARG BASE_IMAGE_TAG=22.04_20240212
ARG PYTHON_VERSION=3.12
ARG CONFIG_FILE="examples/intermediate/MCP/blender/src/json_sanitizer/configs/config-master-flatten.yaml"

FROM ${BASE_IMAGE_URL}:${BASE_IMAGE_TAG}

COPY --from=ghcr.io/astral-sh/uv:0.6.17 /uv /uvx /bin/
ARG AIQ_VERSION
ARG PYTHON_VERSION
ARG CONFIG_FILE
ENV PYTHONDONTWRITEBYTECODE=1
ENV REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt
ENV SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt

RUN apt-get update && \
    apt-get install -y ca-certificates curl && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /workspace
COPY ./ /workspace/

#
# ---- SECTION D'INSTALLATION CORRIGÉE ----
#
RUN --mount=type=cache,id=uv_cache,target=/root/.cache/uv,sharing=locked \
    # On utilise des UNDERSCORES (_) dans les noms de variables, pas des tirets (-).
    export SETUPTOOLS_SCM_PRETEND_VERSION_FOR_AIQTOOLKIT=${AIQ_VERSION} && \
    export SETUPTOOLS_SCM_PRETEND_VERSION_FOR_AIQTOOLKIT_LANGCHAIN=${AIQ_VERSION} && \
    export SETUPTOOLS_SCM_PRETEND_VERSION_FOR_AIQTOOLKIT_TEST=${AIQ_VERSION} && \
    export SETUPTOOLS_SCM_PRETEND_VERSION_FOR_BLENDER_VOICE_COMMAND=${AIQ_VERSION} && \
    \
    # On installe les dépendances et les packages en mode éditable
    uv venv --python ${PYTHON_VERSION} /workspace/.venv && \
    uv pip install -e '.[telemetry]' --link-mode=copy --compile-bytecode --python ${PYTHON_VERSION} && \
    uv pip install -e ./examples/intermediate/MCP/blender --link-mode=copy --compile-bytecode --python ${PYTHON_VERSION}

ENV PATH="/workspace/.venv/bin:$PATH"

ENTRYPOINT ["/bin/bash", "-c", "aiq serve --config_file=/workspace/examples/intermediate/MCP/blender/src/json_sanitizer/configs/config-master-flatten.yaml \
    --host 0.0.0.0"]