FROM ubuntu:22.04 AS builder
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc g++ make && \
    rm -rf /var/lib/apt/lists/*

FROM ubuntu:22.04
COPY --from=builder /usr/bin/gcc /usr/bin/
COPY --from=builder /usr/bin/g++ /usr/bin/
COPY --from=builder /usr/lib/gcc /usr/lib/gcc
COPY --from=builder /usr/lib/x86_64-linux-gnu /usr/lib/x86_64-linux-gnu
COPY --from=builder /usr/include /usr/include
COPY --from=builder /lib/x86_64-linux-gnu /lib/x86_64-linux-gnu
COPY --from=builder /lib64 /lib64

RUN useradd -m -s /bin/bash judge
COPY run.sh /opt/judge/run.sh
RUN chmod +x /opt/judge/run.sh

USER judge
WORKDIR /home/judge
ENTRYPOINT ["/opt/judge/run.sh"]
