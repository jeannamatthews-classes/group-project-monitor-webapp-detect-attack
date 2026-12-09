FROM nginx:alpine3.24

COPY bbs.conf /etc/nginx/conf.d/bbs.conf
COPY cert.pem /etc/nginx/cert.pem
COPY key.pem /etc/nginx/key.pem

# add dnsmasq as a workaround for podman DNS being stupid
RUN apk update
RUN apk add dnsmasq

RUN echo "dnsmasq -k &" > /docker-entrypoint.d/dnsmasq.sh
RUN chmod +x /docker-entrypoint.d/dnsmasq.sh