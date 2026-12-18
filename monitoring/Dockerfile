FROM grafana/alloy:latest

COPY config.alloy /etc/alloy/config.alloy

CMD ["run", "--storage.path=/tmp/alloy", "/etc/alloy/config.alloy"]