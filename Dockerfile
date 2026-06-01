FROM ubuntu:latest
LABEL authors="yanghyojun"

ENTRYPOINT ["top", "-b"]

FROM docker.elastic.co/elasticsearch/elasticsearch:8.15.0
RUN elasticsearch-plugin install analysis-nori