FROM debian:bookworm

ARG PY_VERSION=3.12.12
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential pkg-config ca-certificates curl wget xz-utils git \
        gdb file procps less vim \
        libssl-dev zlib1g-dev libbz2-dev libreadline-dev libsqlite3-dev \
        libncursesw5-dev libffi-dev liblzma-dev uuid-dev libgdbm-dev \
        libgdbm-compat-dev tk-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /usr/src
RUN wget -q https://www.python.org/ftp/python/${PY_VERSION}/Python-${PY_VERSION}.tar.xz \
    && tar xf Python-${PY_VERSION}.tar.xz \
    && mv Python-${PY_VERSION} cpython \
    && rm Python-${PY_VERSION}.tar.xz

WORKDIR /usr/src/cpython
RUN ./configure \
        --prefix=/usr/local \
        --enable-shared \
        LDFLAGS="-Wl,-rpath,/usr/local/lib" \
        CFLAGS="-O0 -g3 -fno-omit-frame-pointer" \
    && make -j"$(nproc)" \
    && make install \
    && ldconfig \
    && ln -sf /usr/local/bin/python3.12 /usr/local/bin/python \
    && ln -sf /usr/local/bin/pip3.12 /usr/local/bin/pip

COPY chall.py /work/

WORKDIR /work
CMD ["/bin/bash"]
