FROM python:3.15

RUN groupadd --gid 1000 bbs \
    && useradd --uid 1000 --gid 1000 -m bbs \
    && mkdir -p /var/log/bbs \
    && chown -R bbs:bbs /var/log/bbs

WORKDIR /home/bbs

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=bbs:bbs bbs ./bbs

USER bbs

EXPOSE 5000

ENTRYPOINT [ "python3", "-m", "bbs" ]