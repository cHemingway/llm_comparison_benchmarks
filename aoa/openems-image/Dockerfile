# openEMS built from source, for both the scorer and the models' image:
#   docker build -t bench-openems:local aoa/openems-image
# There is no usable openEMS package on PyPI or in Ubuntu 24.04. The build takes a few minutes.
FROM ubuntu:24.04 AS build

ARG OPENEMS_VERSION=v0.37.0
RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates git build-essential cmake python3-dev python3-venv \
        libhdf5-dev libboost-all-dev libcgal-dev libtinyxml-dev libvtk9-dev \
    && rm -rf /var/lib/apt/lists/*
RUN git clone --recursive --branch ${OPENEMS_VERSION} https://github.com/thliebig/openEMS-Project.git /src \
    && cd /src && ./update_openEMS.sh /opt/openEMS --python --disable-GUI \
    && /opt/openEMS/venv/bin/pip install --no-cache-dir gerbonara==1.6.3 shapely==2.1.2 scipy

FROM ubuntu:24.04
# The -dev packages bring the right versions of the libraries openEMS runs on.
RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 python3-venv libhdf5-dev libboost-all-dev libtinyxml-dev \
        libvtk9-dev \
    && rm -rf /var/lib/apt/lists/*
COPY --from=build /opt/openEMS /opt/openEMS
ENV PATH="/opt/openEMS/bin:${PATH}"
RUN /opt/openEMS/venv/bin/python -c "import openEMS, CSXCAD"
