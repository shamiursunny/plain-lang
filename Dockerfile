# Run Plain jobs in a container:  docker build -t plain . && docker run --rm -v "$PWD":/job --env-file secrets.env plain myjob.plain --timeout 900
FROM python:3.12-slim
RUN useradd --create-home --uid 1000 plain
COPY plain.py /usr/local/lib/plain/plain.py
RUN printf '#!/bin/sh\nexec python /usr/local/lib/plain/plain.py "$@"\n' > /usr/local/bin/plain && chmod +x /usr/local/bin/plain
USER plain
WORKDIR /job
ENTRYPOINT ["plain"]
