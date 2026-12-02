FROM python:3.15


RUN adduser bbs
RUN mkdir -p /var/log/bbs && chown -R bbs:bbs /var/log/bbs 
USER bbs

WORKDIR /home/bbs

COPY requirements.txt requirements.txt
RUN pip install -r requirements.txt

COPY bbs bbs

ENTRYPOINT [ "python3", "-m", "bbs" ]