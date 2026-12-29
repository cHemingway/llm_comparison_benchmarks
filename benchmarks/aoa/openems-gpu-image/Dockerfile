# openEMS with its unreleased GPU engine for NVIDIA cards, for both the scorer and the models' image:
#   docker build -t bench-openems-gpu:local benchmarks/aoa/openems-gpu-image
#   docker run --rm --gpus all -e SIM_ENGINE=gpu ...
# It follows openEMS's own CI job for CUDA. SIM_ENGINE=cpu picks the new CPU engine, which needs no GPU.
# There is no usable openEMS package on PyPI or in Ubuntu 24.04. The build takes about 11 minutes.
FROM nvidia/cuda:12.9.1-devel-ubuntu24.04 AS build

# openEMS-Project of 26 December 2026. Its submodules fix the versions of openEMS (82ca365) and CSXCAD (ce729a6).
ARG OPENEMS_COMMIT=22f9a3936d9fd33b5ec325853c59b43bd0eb9ea7
# RTX 40 series. "all-major" covers every card, and takes longer to build.
ARG CUDA_ARCHITECTURES=89
ARG ROCM_VERSION=7.2.4
RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl gnupg git build-essential cmake python3-dev \
        python3-venv libhdf5-dev libboost-all-dev libcgal-dev libtinyxml-dev libvtk9-dev \
    && rm -rf /var/lib/apt/lists/*
# Only AMD's HIP headers, which openEMS compiles as CUDA. Their packages would pull in a driver.
RUN curl -fsSL https://repo.radeon.com/rocm/rocm.gpg.key | gpg --dearmor > /usr/share/keyrings/rocm.gpg \
    && echo "deb [arch=amd64 signed-by=/usr/share/keyrings/rocm.gpg] https://repo.radeon.com/rocm/apt/${ROCM_VERSION} noble main" \
        > /etc/apt/sources.list.d/rocm.list \
    && apt-get update && mkdir /tmp/hip && cd /tmp/hip \
    && apt-get download hip-dev hip-runtime-nvidia \
    && for deb in *.deb; do dpkg -x "$deb" /opt/hip; done \
    && ln -s /opt/hip/opt/rocm-* /opt/rocm-headers \
    && ls /opt/rocm-headers/include/hip/nvidia_detail/nvidia_hip_runtime.h \
    && rm -rf /tmp/hip /var/lib/apt/lists/*
RUN git clone https://github.com/thliebig/openEMS-Project.git /src && cd /src \
    && git checkout ${OPENEMS_COMMIT} && git submodule update --init --recursive \
    && printf 'set(OPENEMS_HIP_AS_CUDA ON)\nset(ENABLE_HIP ON)\nset(HIP_INCLUDE_DIR /opt/rocm-headers/include)\nset(CMAKE_CUDA_ARCHITECTURES %s)\n' \
        "${CUDA_ARCHITECTURES}" > openEMS/localConfig.cmake
# openEMS builds without the GPU engine if anything is missing, so look for its plugin.
RUN cd /src && ./update_openEMS.sh /opt/openEMS --python --disable-GUI || { cat build_*.log; exit 1; }
RUN find /opt/openEMS -iname '*hip*.so*' | grep . \
    && /opt/openEMS/venv/bin/pip install --no-cache-dir gerbonara==1.6.3 shapely==2.1.2 scipy

FROM ubuntu:24.04
RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 python3-venv libhdf5-dev libboost-all-dev libtinyxml-dev \
        libvtk9-dev \
    && rm -rf /var/lib/apt/lists/*
COPY --from=build /opt/openEMS /opt/openEMS
ENV PATH="/opt/openEMS/bin:${PATH}"
RUN /opt/openEMS/venv/bin/python -c "import openEMS, CSXCAD"
