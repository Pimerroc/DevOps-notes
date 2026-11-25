# ЛУЧШЕ НЕ ЮЗАТЬ БОЛЬШЕ ТЕГ latest ЭТА ФИГНЯ ВЕСИТ 302МБ но загржается овердолго 
FROM golang:latest as builder
WORKDIR /app

COPY go.mod go.sum ./
RUN go mod download
COPY . .

FROM builder as build-server
RUN go build -o /bin/server ./server

FROM scratch as prod-server
COPY --from=build-server /bin/server /bin/
ENTRYPOINT /bin/server
