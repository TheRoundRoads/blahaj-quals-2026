FROM docker.io/ubuntu@sha256:27771fb7b40a58237c98e8d3e6b9ecdd9289cec69a857fccfb85ff36294dac20 as app

FROM pwn.red/jail@sha256:ee52ad5fd6cfed7fd8ea30b09792a6656045dd015f9bef4edbbfa2c6e672c28c

COPY --from=app / /srv

COPY --chmod=0555 ./main /srv/app/run
COPY --chmod=0444 ./flag.txt /srv/app/flag.txt
